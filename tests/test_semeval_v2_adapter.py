# -*- coding: utf-8 -*-
import os
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock

import torch

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from AI.phobert.base_v2.semeval_v2.finetune.train_phobert_semeval_v2 import POLARITY2ID, TAG2ID
from bigdata.ai_service.semeval_v2_adapter import (
    BartphoSemEvalAdapter,
    PhoBertSemEvalASTEPredictor,
    _span_text_from_word_indices,
    tokenize_with_char_spans,
)


class _StubTokenizer:
    """Minimal word-to-id tokenizer mirroring PhoBERT BPE conventions."""

    bos_token_id = 0
    eos_token_id = 2
    unk_token = "<unk>"

    def tokenize(self, word: str):
        if word == "chết_máy":
            return ["chết@@", "máy"]
        return [word]

    def convert_tokens_to_ids(self, tokens):
        return [idx + 10 for idx, _ in enumerate(tokens)]


class _StubPhoBertSemEvalModel(torch.nn.Module):
    """Lightweight deterministic stand-in for `PhoBertForSemEvalASTE`."""

    def __init__(self, bio_sequence, pair_logits_by_call=None):
        super().__init__()
        self.bio_sequence = bio_sequence
        self.pair_logits_by_call = list(pair_logits_by_call or [])

    def forward(self, input_ids, attention_mask):
        seq_len = input_ids.size(1)
        hidden = 4
        seq_out = torch.arange(seq_len * hidden, dtype=torch.float32).reshape(1, seq_len, hidden)
        bio_logits = torch.full((1, seq_len, len(TAG2ID)), -10.0)
        for idx in range(seq_len):
            tag = self.bio_sequence[idx] if idx < len(self.bio_sequence) else "O"
            bio_logits[0, idx, TAG2ID[tag]] = 10.0
        return {"sequence_output": seq_out, "bio_logits": bio_logits}

    def extract_span_repr(self, sequence_output, start_idx, end_idx):
        if start_idx == end_idx:
            return sequence_output[start_idx]
        return sequence_output[start_idx:end_idx + 1].mean(dim=0)

    def pair_dense(self, feats):
        return feats

    def polarity_head(self, pair_h):
        n = pair_h.size(0)
        if self.pair_logits_by_call:
            return torch.tensor(self.pair_logits_by_call[:n], dtype=torch.float32)
        return torch.zeros((n, len(POLARITY2ID)), dtype=torch.float32)


def _make_stub_phobert_predictor(bio_sequence, pair_logits, max_len=256):
    predictor = PhoBertSemEvalASTEPredictor.__new__(PhoBertSemEvalASTEPredictor)
    predictor.device = torch.device("cpu")
    predictor.max_len = max_len
    predictor.tokenizer = _StubTokenizer()
    predictor.model = _StubPhoBertSemEvalModel(bio_sequence, pair_logits)
    return predictor


class SemEvalV2AdapterTokenizationTests(unittest.TestCase):
    def test_preserves_pretokenized_semeval_sentences_one_to_one(self):
        sent = "Tại TP. Hồ Chí Minh , Đến chiều 11 / 9 , nước vẫn chưa rút hết ."
        tokens, spans, text_nfc = tokenize_with_char_spans(sent)
        self.assertEqual(tokens, sent.split())
        for (start, end), tok in zip(spans, tokens):
            self.assertEqual(text_nfc[start:end], tok)

    def test_detaches_attached_punctuation_and_recovers_verbatim_spans(self):
        raw = "Đường Võ Văn Ngân ngập sâu lút bánh xe, chết máy hàng loạt."
        tokens, spans, text_nfc = tokenize_with_char_spans(raw)
        self.assertEqual(
            tokens,
            ["Đường", "Võ", "Văn", "Ngân", "ngập", "sâu", "lút", "bánh", "xe", ",", "chết", "máy", "hàng", "loạt", "."],
        )
        aspect = _span_text_from_word_indices((0, 1, 2, 3), tokens, spans, text_nfc)
        opinion = _span_text_from_word_indices((4, 5, 6, 7, 8, 9, 10, 11, 12, 13), tokens, spans, text_nfc)
        self.assertEqual(aspect, "Đường Võ Văn Ngân")
        self.assertEqual(opinion, "ngập sâu lút bánh xe, chết máy hàng loạt")
        self.assertIn(aspect, raw)
        self.assertIn(opinion, raw)

    def test_handles_abbreviations_and_emojis(self):
        raw = "Ngập nước ở Q.7 và TP.HCM rồi 😭😭!"
        tokens, spans, text_nfc = tokenize_with_char_spans(raw)
        self.assertEqual(tokens, ["Ngập", "nước", "ở", "Q.", "7", "và", "TP.", "HCM", "rồi", "😭", "😭", "!"])
        self.assertEqual(_span_text_from_word_indices((6, 7), tokens, spans, text_nfc), "TP.HCM")
        self.assertEqual(_span_text_from_word_indices((3, 4), tokens, spans, text_nfc), "Q.7")

    def test_non_contiguous_indices_fallback_and_bounds(self):
        tokens = ["đường", "A", "ngập", "sâu"]
        spans = [(0, 5), (6, 7), (8, 12), (13, 16)]
        text_nfc = "đường A ngập sâu"
        self.assertEqual(_span_text_from_word_indices((0, 2), tokens, spans, text_nfc), "đường ngập")
        self.assertEqual(_span_text_from_word_indices((99,), tokens, spans, text_nfc), "")


class PhoBertSemEvalDecodeTests(unittest.TestCase):
    def test_decodes_bio_spans_filters_none_and_computes_confidence(self):
        # Text: "Đường A ngập sâu, xe chết_máy." -> BPE adds subtoken for "chết_máy"
        # Word indices: 0=Đường, 1=A, 2=ngập, 3=sâu, 4=,, 5=xe, 6=chết_máy(2 BPE), 7=.
        # Input IDs shifted by +1 for <s>:
        # 0:<s>, 1:Đường, 2:A, 3:ngập, 4:sâu, 5:,, 6:xe, 7:chết@@, 8:máy, 9:., 10:</s>
        bio = ["O", "B-ASP", "I-ASP", "B-OPN", "I-OPN", "O", "O", "B-OPN", "I-OPN", "O", "O"]
        # Pairs in order: (asp0, opn0) -> NEG, (asp0, opn1) -> NONE
        logits = [
            [-5.0, 5.0, -5.0, -5.0],  # NEG
            [5.0, -5.0, -5.0, -5.0],  # NONE (should be filtered out)
        ]
        predictor = _make_stub_phobert_predictor(bio, logits)
        res = predictor.predict("Đường A ngập sâu, xe chết_máy.")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["aspect"], "Đường A")
        self.assertEqual(res[0]["opinion"], "ngập sâu")
        self.assertEqual(res[0]["polarity"], "NEG")
        self.assertGreater(res[0]["confidence"], 0.99)

    def test_deduplicates_identical_text_triplets_keeping_highest_confidence(self):
        # Two identical-text pairs ("A", "ngập", POS) with different polarity logits
        # Words: "A ngập và A ngập" -> 0:<s>, 1:A, 2:ngập, 3:và, 4:A, 5:ngập, 6:</s>
        bio = ["O", "B-ASP", "B-OPN", "O", "B-ASP", "B-OPN", "O"]
        logits = [
            [0.0, 0.0, 1.0, 0.0],    # (A0, ngap0) POS low conf
            [5.0, 0.0, 0.0, 0.0],    # (A0, ngap1) NONE
            [5.0, 0.0, 0.0, 0.0],    # (A1, ngap0) NONE
            [-5.0, -5.0, 5.0, -5.0], # (A1, ngap1) POS high conf
        ]
        predictor = _make_stub_phobert_predictor(bio, logits)
        res = predictor.predict("A ngập và A ngập")
        self.assertEqual(len(res), 1)
        self.assertEqual((res[0]["aspect"], res[0]["opinion"], res[0]["polarity"]), ("A", "ngập", "POS"))
        self.assertGreater(res[0]["confidence"], 0.99)

    def test_empty_text_and_max_len_truncation_are_safe(self):
        bio = ["O", "B-ASP", "B-OPN", "O"]
        logits = [[-5.0, -5.0, -5.0, 5.0]]  # NEU
        predictor = _make_stub_phobert_predictor(bio, logits, max_len=4)
        self.assertEqual(predictor.predict(""), [])
        self.assertEqual(predictor.predict("   "), [])
        res = predictor.predict("Sài Gòn ngập sâu hôm nay")
        self.assertEqual(len(res), 1)
        self.assertEqual((res[0]["aspect"], res[0]["opinion"], res[0]["polarity"]), ("Sài", "Gòn", "NEU"))


class BartphoSemEvalAdapterTests(unittest.TestCase):
    def test_bartpho_adapter_maps_spaced_indices_back_to_verbatim_raw_text(self):
        adapter = BartphoSemEvalAdapter.__new__(BartphoSemEvalAdapter)
        adapter.num_beams = 1
        adapter.predictor = SimpleNamespace(
            predict=MagicMock(
                return_value={
                    "input_text": "Đường Võ Văn Ngân ngập sâu , xe chết máy .",
                    "raw_output": "( 0 1 2 3 | 4 5 6 7 8 9 | NEG )",
                    "triplets": [{"aspect": "Đường Võ Văn Ngân", "opinion": "ngập sâu , xe chết máy", "polarity": "NEG"}],
                    "semeval_triplets": [((0, 1, 2, 3), (4, 5, 6, 7, 8, 9), "neg")],
                }
            )
        )
        res = adapter.predict("Đường Võ Văn Ngân ngập sâu, xe chết máy.")
        adapter.predictor.predict.assert_called_once_with(
            "Đường Võ Văn Ngân ngập sâu , xe chết máy .", max_length=160, num_beams=1
        )
        self.assertEqual(
            res["triplets"],
            [{"aspect": "Đường Võ Văn Ngân", "opinion": "ngập sâu, xe chết máy", "polarity": "NEG"}],
        )

    def test_bartpho_adapter_handles_empty_and_linearized_fallback(self):
        adapter = BartphoSemEvalAdapter.__new__(BartphoSemEvalAdapter)
        adapter.num_beams = 1
        fallback_payload = {
            "input_text": "Trời nắng đẹp .",
            "raw_output": "[]",
            "triplets": [],
            "semeval_triplets": [],
        }
        adapter.predictor = SimpleNamespace(predict=MagicMock(return_value=fallback_payload))
        self.assertEqual(adapter.predict("")["triplets"], [])
        self.assertEqual(adapter.predict("Trời nắng đẹp."), fallback_payload)


if __name__ == "__main__":
    unittest.main()
