# -*- coding: utf-8 -*-
"""Serving adapters for `semeval_v2` ASTE checkpoints inside `ai_microservice.py`."""

import os
import json
from pathlib import Path
import re
import sys
import unicodedata
from typing import Any, Dict, List, Optional, Tuple

import torch
from transformers import AutoTokenizer

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from AI.bartpho.syllable_base.semeval_v2.test.inference_semeval_v2 import (
    ASTEPredictor as _BartphoSemEvalPredictor,
)
from AI.phobert.base_v2.semeval_v2.finetune.train_phobert_semeval_v2 import (
    ID2POLARITY,
    ID2TAG,
    POLARITY2ID,
    PhoBertForSemEvalASTE,
    align_words_to_bpe,
)

# Preserves already space-tokenized SemEval inputs 1-to-1 while detaching
# attached punctuation/emojis on raw social posts (keeping abbreviations like TP., Q.7).
_TOKEN_SPLIT_RE = re.compile(
    r"(?:[Tt][Pp]\.|[PpQq]\.(?=\s*\d)|[A-ZĐ]{1,4}\.(?=[A-Za-zÀ-ỹ0-9]))|\w+|[^\w\s]",
    re.UNICODE,
)


def tokenize_with_char_spans(text: str) -> Tuple[List[str], List[Tuple[int, int]], str]:
    """Tokenize text while retaining exact character spans in NFC-normalized text."""
    text_nfc = unicodedata.normalize("NFC", text or "")
    tokens: List[str] = []
    spans: List[Tuple[int, int]] = []
    for match in _TOKEN_SPLIT_RE.finditer(text_nfc):
        tokens.append(match.group())
        spans.append((match.start(), match.end()))
    return tokens, spans, text_nfc


def _span_text_from_word_indices(
    word_indices: Tuple[int, ...],
    tokens: List[str],
    char_spans: List[Tuple[int, int]],
    text_nfc: str,
) -> str:
    """Recover verbatim substring from predicted token indices."""
    valid = [i for i in word_indices if 0 <= i < len(tokens)]
    if not valid:
        return ""
    if valid == list(range(valid[0], valid[-1] + 1)):
        return text_nfc[char_spans[valid[0]][0]:char_spans[valid[-1]][1]].strip()
    return " ".join(tokens[i] for i in valid).strip()


def _load_tokenizer(checkpoint_dir: str, fallback_model_name: str):
    source = (
        checkpoint_dir
        if os.path.exists(os.path.join(checkpoint_dir, "vocab.txt"))
        or os.path.exists(os.path.join(checkpoint_dir, "tokenizer_config.json"))
        else fallback_model_name
    )
    try:
        return AutoTokenizer.from_pretrained(source, local_files_only=True)
    except Exception:
        return AutoTokenizer.from_pretrained(source)


class PhoBertSemEvalASTEPredictor:
    """Adapter wrapping `PhoBertForSemEvalASTE` (`semeval_v2`) for Fast Path serving."""

    def __init__(
        self,
        checkpoint_dir: str,
        device: Optional[str] = None,
        model_name: str = "vinai/phobert-base-v2",
        max_len: int = 256,
        use_fp16: bool = True,
    ):
        self.device = torch.device(device or ("cuda:0" if torch.cuda.is_available() else "cpu"))
        self.max_len = max_len

        weights_path = os.path.join(checkpoint_dir, "phobert_aste_weights.pt")
        if not os.path.isfile(weights_path):
            raise FileNotFoundError(f"Checkpoint file not found: {weights_path}")

        self.tokenizer = _load_tokenizer(checkpoint_dir, model_name)
        # HA1 contains the full encoder. Recreate the published PhoBERT-v2
        # architecture offline and require every parameter to match.
        config = None
        if model_name == "vinai/phobert-base-v2":
            from transformers import RobertaConfig
            config = RobertaConfig(vocab_size=64001, max_position_embeddings=258,
                                   type_vocab_size=1, layer_norm_eps=1e-5,
                                   pad_token_id=1, bos_token_id=0, eos_token_id=2)
        self.model = PhoBertForSemEvalASTE(model_name=model_name, dropout_rate=0.15,
                                           encoder_config=config)
        state_dict = torch.load(weights_path, map_location="cpu", weights_only=True)
        self.model.load_state_dict(state_dict)
        if use_fp16 and self.device.type == "cuda":
            self.model = self.model.half()
        self.model.to(self.device)
        self.model.eval()

    def predict_indexed(self, words: List[str]) -> Tuple[List[Tuple[Tuple[int, ...], Tuple[int, ...], str]], List[float]]:
        """Run `PhoBertForSemEvalASTE` on pre-tokenized words and return word-index triplets + confidences."""
        if not words:
            return [], []

        bpe_tokens, _, bpe2word = align_words_to_bpe(words, self.tokenizer)
        if not bpe_tokens:
            return [], []
        if len(bpe_tokens) > self.max_len - 2:
            bpe_tokens = bpe_tokens[: self.max_len - 2]

        input_ids = [self.tokenizer.bos_token_id] + self.tokenizer.convert_tokens_to_ids(bpe_tokens) + [self.tokenizer.eos_token_id]
        inp_t = torch.tensor([input_ids], dtype=torch.long, device=self.device)
        att_t = torch.ones_like(inp_t)

        with torch.inference_mode():
            outputs = self.model(input_ids=inp_t, attention_mask=att_t)
            seq_out = outputs["sequence_output"][0]
            cls_out = seq_out[0]
            pred_ids = torch.argmax(outputs["bio_logits"][0], dim=-1).cpu().tolist()
            predicted_tags = [ID2TAG[t] for t in pred_ids[: len(input_ids)]]

            aspect_spans: List[List[int]] = []
            opinion_spans: List[List[int]] = []
            curr_asp: Optional[List[int]] = None
            curr_opn: Optional[List[int]] = None

            for idx, tag in enumerate(predicted_tags):
                if tag == "B-ASP":
                    if curr_asp is not None:
                        aspect_spans.append(curr_asp)
                    curr_asp = [idx, idx]
                elif tag == "I-ASP" and curr_asp is not None:
                    curr_asp[1] = idx
                elif curr_asp is not None:
                    aspect_spans.append(curr_asp)
                    curr_asp = None

                if tag == "B-OPN":
                    if curr_opn is not None:
                        opinion_spans.append(curr_opn)
                    curr_opn = [idx, idx]
                elif tag == "I-OPN" and curr_opn is not None:
                    curr_opn[1] = idx
                elif curr_opn is not None:
                    opinion_spans.append(curr_opn)
                    curr_opn = None

            if curr_asp is not None:
                aspect_spans.append(curr_asp)
            if curr_opn is not None:
                opinion_spans.append(curr_opn)

            if not aspect_spans or not opinion_spans:
                return [], []

            candidates = []
            pair_feats = []
            for as_i, ae_i in aspect_spans:
                v_asp = self.model.extract_span_repr(seq_out, as_i, ae_i)
                for os_i, oe_i in opinion_spans:
                    v_opn = self.model.extract_span_repr(seq_out, os_i, oe_i)
                    pair_feats.append(
                        torch.cat([v_asp, v_opn, v_asp * v_opn, torch.abs(v_asp - v_opn), cls_out], dim=-1)
                    )
                    candidates.append(((as_i, ae_i), (os_i, oe_i)))

            pair_h = self.model.pair_dense(torch.stack(pair_feats, dim=0))
            pol_logits = self.model.polarity_head(pair_h)
            pol_probs = torch.softmax(pol_logits, dim=-1)
            pred_pols = torch.argmax(pol_probs, dim=-1).cpu().tolist()

        indexed_triplets: List[Tuple[Tuple[int, ...], Tuple[int, ...], str]] = []
        confidences: List[float] = []
        for idx, (asp_span, opn_span) in enumerate(candidates):
            pol_id = pred_pols[idx]
            if pol_id == POLARITY2ID["NONE"]:
                continue
            a_words = tuple(sorted({bpe2word[b] for b in range(max(0, asp_span[0] - 1), asp_span[1]) if b in bpe2word}))
            o_words = tuple(sorted({bpe2word[b] for b in range(max(0, opn_span[0] - 1), opn_span[1]) if b in bpe2word}))
            if a_words and o_words:
                indexed_triplets.append((a_words, o_words, ID2POLARITY[pol_id]))
                confidences.append(float(pol_probs[idx, pol_id].item()))

        return indexed_triplets, confidences

    def predict(self, text: str) -> List[Dict[str, Any]]:
        """Predict structured ASTE triplets matching `ai_microservice.execute_fast_path`."""
        if not text or not text.strip():
            return []

        tokens, char_spans, text_nfc = tokenize_with_char_spans(text)
        indexed_triplets, confidences = self.predict_indexed(tokens)
        if not indexed_triplets:
            return []

        results: List[Dict[str, Any]] = []
        seen_idx: Dict[Tuple[str, str, str], int] = {}
        for (a_words, o_words, pol), conf in zip(indexed_triplets, confidences):
            asp_str = _span_text_from_word_indices(a_words, tokens, char_spans, text_nfc)
            opn_str = _span_text_from_word_indices(o_words, tokens, char_spans, text_nfc)
            if not asp_str or not opn_str:
                continue
            key = (asp_str.lower(), opn_str.lower(), pol)
            rounded_conf = round(conf, 4)
            if key in seen_idx:
                prev_pos = seen_idx[key]
                if rounded_conf > results[prev_pos]["confidence"]:
                    results[prev_pos]["confidence"] = rounded_conf
                continue
            seen_idx[key] = len(results)
            results.append({
                "aspect": asp_str,
                "opinion": opn_str,
                "polarity": pol,
                "confidence": rounded_conf,
            })

        return results


class BartphoSemEvalAdapter:
    """Thin wrapper around `semeval_v2` BARTpho `ASTEPredictor` for raw text alignment."""

    surface = False  # Default for legacy index-based predictors.

    def __init__(
        self,
        checkpoint_dir: str,
        device: Optional[str] = None,
        num_beams: Optional[int] = None,
        use_fp16: bool = True,
    ):
        target_device = torch.device(device or ("cuda:0" if torch.cuda.is_available() else "cpu"))
        # Load on CPU first so FP16 conversion happens before allocating GPU memory.
        self.predictor = _BartphoSemEvalPredictor(checkpoint_dir=checkpoint_dir, device="cpu")
        if use_fp16 and target_device.type == "cuda":
            self.predictor.model = self.predictor.model.half()
        self.predictor.model = self.predictor.model.to(target_device)
        self.predictor.device = target_device
        meta_path = Path(checkpoint_dir) / "training_meta.json"
        meta = json.loads(meta_path.read_bytes()) if meta_path.is_file() else {}
        self.num_beams = num_beams if num_beams is not None else int(meta.get("num_beams", 1))
        self.surface = meta.get("target_mode") == "surface"
        self.delimiter = meta.get("surface_delimiter", "|")

    @property
    def model(self):
        return self.predictor.model

    @model.setter
    def model(self, value):
        self.predictor.model = value

    def predict(self, text: str, max_length: Optional[int] = None, num_beams: Optional[int] = None) -> Dict[str, Any]:
        if not text or not text.strip():
            return {"input_text": "", "raw_output": "[]", "triplets": [], "semeval_triplets": []}

        tokens, char_spans, text_nfc = tokenize_with_char_spans(text)
        spaced_text = " ".join(tokens)
        beams = self.num_beams if num_beams is None else num_beams
        with torch.inference_mode():
            # Repeated locations in separate triples are valid in surface mode.
            res = self.predictor.predict(
                spaced_text, max_length=max_length or (216 if self.surface else 160),
                num_beams=beams, **({"no_repeat_ngram_size": 0} if self.surface else {}),
            )

        semeval_triplets = res.get("semeval_triplets") or []
        if self.surface:
            from AI.adapters.semeval_v2_loader import (
                parse_semeval_v2_surface_string, align_text_triplets_to_indices,
            )
            surface = parse_semeval_v2_surface_string(res["raw_output"], self.delimiter)
            semeval_triplets, _ = align_text_triplets_to_indices(tokens, surface)
        elif not semeval_triplets:
            return res

        triplets: List[Dict[str, Any]] = []
        seen = set()
        for a_idx, o_idx, pol in semeval_triplets:
            asp_str = _span_text_from_word_indices(a_idx, tokens, char_spans, text_nfc)
            opn_str = _span_text_from_word_indices(o_idx, tokens, char_spans, text_nfc)
            pol_up = str(pol).upper()
            if asp_str and opn_str:
                key = (asp_str.lower(), opn_str.lower(), pol_up)
                if key not in seen:
                    seen.add(key)
                    triplets.append({"aspect": asp_str, "opinion": opn_str, "polarity": pol_up})

        return {
            "input_text": text_nfc.strip(),
            "raw_output": res.get("raw_output", ""),
            "triplets": triplets,
            "semeval_triplets": semeval_triplets,
        }
