# -*- coding: utf-8 -*-
"""Unit tests for Stage 1 evaluation metrics, bootstrap CI, collate padding, Seq2Seq surface mode, and LLM few-shot."""

import json
import os
import sys
import tempfile
import unittest

import torch

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from AI.adapters import semeval_v2_loader as loader
from AI.adapters.seq2seq_semeval_v2 import (
    Seq2SeqSemEvalDataset,
    _load_seq2seq_tokenizer,
    _resolve_eval_target_mode,
)
from AI.phobert.base_v2.semeval_v2.finetune.train_phobert_semeval_v2 import (
    semeval_collate_fn as phobert_collate_fn,
)
from AI.vit5.base.semeval_v2.finetune.train_vit5_semeval_v2 import VIT5_BASE_CFG
from AI.xlm_roberta.base.semeval_v2.finetune.train_xlm_roberta_semeval_v2 import (
    semeval_collate_fn as xlmr_collate_fn,
)
from scripts.benchmarks import benchmark_heuristic_baseline as heur_eval
from scripts.benchmarks import benchmark_llm_eval as llm_eval
from scripts.benchmarks import bootstrap_significance as boot


class _DummyTokenizer:
    pad_token_id = 1

    def __call__(self, text, max_length=256, padding=False, truncation=True, return_tensors=None):
        ids = [0] + [10 + (i % 50) for i, _ in enumerate(text.split())][: max_length - 2] + [2]
        return {"input_ids": ids, "attention_mask": [1] * len(ids)}


class RelaxedAndIoUMetricsTests(unittest.TestCase):
    def test_strict_iou50_and_relaxed_monotonicity_and_matching(self):
        # Sentence 0: partial overlap IoU(O)=2/3 >= 0.50 -> matches IoU50 & Relaxed, not Strict
        # Sentence 1: tiny overlap IoU(O)=1/4 < 0.50 -> matches Relaxed only
        # Sentence 2: polarity mismatch -> matches none
        # Sentence 3: two preds overlapping one gold (IoU=1/3 < 0.50) -> 1-to-1 optimal match caps Relaxed TP at 1
        # Sentence 4: exact boundary IoU(O)=1/2 == 0.50 -> matches IoU50 & Relaxed
        gold = [
            [((0, 1), (3, 4), "NEG")],
            [((0,), (2, 3, 4), "POS")],
            [((0,), (2,), "NEG")],
            [((0,), (2, 3, 4), "NEG")],
            [((0,), (2, 3), "NEG")],
        ]
        pred = [
            [((0, 1), (3, 4, 5), "NEG")],
            [((0,), (4, 5), "POS")],
            [((0,), (2,), "POS")],
            [((0,), (2,), "NEG"), ((0,), (3,), "NEG")],
            [((0,), (2,), "NEG")],
        ]
        m = loader.compute_semeval_v2_metrics(gold, pred)
        self.assertEqual(m["Triplet_Strict_Match"]["Correct"], 0)
        self.assertEqual(m["Triplet_IoU_50"]["Correct"], 2)
        self.assertEqual(m["Triplet_Relaxed_Overlap"]["Correct"], 4)
        self.assertGreaterEqual(
            m["Triplet_Relaxed_Overlap"]["F1"],
            m["Triplet_IoU_50"]["F1"],
        )
        self.assertGreaterEqual(
            m["Triplet_IoU_50"]["F1"],
            m["Triplet_Strict_Match"]["F1"],
        )

    def test_hungarian_fallback_matches_optimal_cardinality(self):
        weights = [
            [1000.6, 1000.9, 0.0],
            [1000.5, 0.0, 0.0],
        ]
        # Optimal cardinality is 2: row0->col1, row1->col0
        pairs = loader._hungarian_max_weight(weights)
        matched_valid = sum(1 for r, c in pairs if weights[r][c] > 0)
        self.assertEqual(matched_valid, 2)


class SurfaceLinearizationAndAlignmentTests(unittest.TestCase):
    def test_surface_roundtrip_handles_parentheses_and_nearest_occurrence(self):
        # 0:Đường 1:A 2:ngập 3:sâu 4:, 5:sau 6:đó 7:đường 8:A 9:tại 10:TP.HCM 11:đã 12:rút 13:nước 14:( 15:27_9 16:) 17:.
        sent = "Đường A ngập sâu , sau đó đường A tại TP.HCM đã rút nước ( 27_9 ) ."
        tokens = sent.split()
        # Gold refers to second "đường A" near "đã rút nước ( 27_9 )"
        triplets = [((7, 8), (11, 12, 13, 14, 15, 16), "POS")]
        surface = loader.format_semeval_v2_surface_target(tokens, triplets)
        self.assertEqual(surface, "( đường A | đã rút nước ( 27_9 ) | POS )")

        parsed = loader.parse_semeval_v2_surface_string(surface + " ; ( TP. HCM | ngập sâu | NEG )")
        self.assertEqual(len(parsed), 2)
        self.assertEqual(parsed[0], ("đường A", "đã rút nước ( 27_9 )", "POS"))
        self.assertEqual(parsed[1], ("TP. HCM", "ngập sâu", "NEG"))

        aligned, unaligned = loader.align_text_triplets_to_indices(tokens, parsed)
        self.assertEqual(unaligned, 0)
        # First triplet picks second "đường A" (7,8) closest to (11..16); second aligns TP.HCM -> (10,)
        self.assertIn(((7, 8), (11, 12, 13, 14, 15, 16), "POS"), aligned)
        self.assertIn(((10,), (2, 3), "NEG"), aligned)

    def test_surface_dataset_and_vit5_defaults(self):
        self.assertEqual(VIT5_BASE_CFG.default_model_name, "VietAI/vit5-base")
        self.assertEqual(VIT5_BASE_CFG.default_target_mode, "surface")
        self.assertEqual(VIT5_BASE_CFG.default_num_beams, 4)
        self.assertEqual(VIT5_BASE_CFG.surface_delimiter, "::")

        with tempfile.TemporaryDirectory() as tmp:
            data_file = os.path.join(tmp, "sample.txt")
            with open(data_file, "w", encoding="utf-8") as f:
                f.write("Đường A ngập sâu .####[([0, 1], [2, 3], 'NEG')]\n")
                f.write("Tin quảng cáo .####[]\n")

            tok = _DummyTokenizer()
            ds_surface = Seq2SeqSemEvalDataset(data_file, tok, target_mode="surface")
            self.assertEqual(ds_surface.samples[0]["target_text"], "( Đường A | ngập sâu | NEG )")
            self.assertEqual(ds_surface.samples[1]["target_text"], "None")

            ds_vit5 = Seq2SeqSemEvalDataset(
                data_file, tok, target_mode="surface", surface_delimiter=VIT5_BASE_CFG.surface_delimiter
            )
            self.assertEqual(ds_vit5.samples[0]["target_text"], "( Đường A :: ngập sâu :: NEG )")
            self.assertEqual(ds_vit5.samples[1]["target_text"], "None")

            parsed_vit5 = loader.parse_semeval_v2_surface_string(
                "( Đường A :: ngập sâu ( 27_9 ) :: NEG ) ; ( Đường B :: kẹt xe :: NEG )",
                delimiter="::",
            )
            self.assertEqual(
                parsed_vit5,
                [
                    ("Đường A", "ngập sâu ( 27_9 )", "NEG"),
                    ("Đường B", "kẹt xe", "NEG"),
                ],
            )
            self.assertEqual(
                loader.parse_semeval_v2_surface_string("( Đường A :: ngập sâu :: NEG )"),
                [("Đường A", "ngập sâu", "NEG")],
            )

            meta_dir = os.path.join(tmp, "ckpt")
            os.makedirs(meta_dir)
            with open(os.path.join(meta_dir, "training_meta.json"), "w", encoding="utf-8") as mf:
                json.dump({"target_mode": "surface"}, mf)
            self.assertEqual(_resolve_eval_target_mode(meta_dir, "auto", "index"), "surface")
            self.assertEqual(_resolve_eval_target_mode(meta_dir, "index", "surface"), "index")

    def test_vit5_real_tokenizer_surface_roundtrip_no_unk(self):
        # Verify cached VietAI/vit5-base tokenizer encodes & decodes `::` without <unk>.
        try:
            tok = _load_seq2seq_tokenizer("VietAI/vit5-base")
        except Exception:
            self.skipTest("VietAI/vit5-base not available in local HuggingFace cache")
        sent = "Đường A ngập sâu , giao_thông ùn_tắc ."
        tokens = sent.split()
        triplets = [((0, 1), (2, 3), "NEG"), ((5,), (6,), "NEG")]
        target = loader.format_semeval_v2_surface_target(
            tokens, triplets, delimiter=VIT5_BASE_CFG.surface_delimiter
        )
        ids = tok.encode(target)
        if tok.unk_token_id is not None:
            self.assertNotIn(tok.unk_token_id, ids)
        decoded = tok.decode(ids, skip_special_tokens=True)
        parsed = loader.parse_semeval_v2_surface_string(
            decoded, delimiter=VIT5_BASE_CFG.surface_delimiter
        )
        aligned, unaligned = loader.align_text_triplets_to_indices(tokens, parsed)
        self.assertEqual(unaligned, 0)
        self.assertEqual(aligned, triplets)

    def test_seq2seq_tokenizer_loader_falls_back_on_type_error(self):
        from unittest.mock import patch

        sentinel = object()
        with (
            patch("AI.adapters.seq2seq_semeval_v2.AutoTokenizer.from_pretrained", side_effect=TypeError("dict")),
            patch("AI.adapters.seq2seq_semeval_v2.PreTrainedTokenizerFast.from_pretrained", return_value=sentinel) as mock_fast,
        ):
            self.assertIs(_load_seq2seq_tokenizer("VietAI/vit5-base"), sentinel)
            mock_fast.assert_called_once_with("VietAI/vit5-base")


class CollatePaddingTests(unittest.TestCase):
    def test_phobert_and_xlmr_collate_use_pad_token_id_not_zero(self):
        phobert_batch = [
            {"input_ids": [0, 10, 11, 2], "bio_tags": [0, 1, 3, 0], "seq_len": 4, "pad_token_id": 1},
            {"input_ids": [0, 12, 2], "bio_tags": [0, 1, 0], "seq_len": 3, "pad_token_id": 1},
        ]
        out_p = phobert_collate_fn(phobert_batch, pad_token_id=1)
        self.assertEqual(out_p["input_ids"][1, 3].item(), 1)
        self.assertEqual(out_p["attention_mask"][1, 3].item(), 0)
        self.assertEqual(out_p["bio_tags"][1, 3].item(), -100)

        xlmr_batch = [
            {"input_ids": [0, 20, 21, 2], "attention_mask": [1, 1, 1, 1], "bio_tags": [0, 1, 3, 0], "pad_token_id": 1},
            {"input_ids": [0, 22, 2], "attention_mask": [1, 1, 1], "bio_tags": [0, 1, 0], "pad_token_id": 1},
        ]
        out_x = xlmr_collate_fn(xlmr_batch, pad_token_id=1)
        self.assertEqual(out_x["input_ids"][1, 3].item(), 1)
        self.assertEqual(out_x["attention_mask"][1, 3].item(), 0)
        self.assertEqual(out_x["bio_tags"][1, 3].item(), -100)


class BootstrapAndLLMTests(unittest.TestCase):
    def test_bootstrap_ci_koehn_and_multiseed_tables(self):
        with tempfile.TemporaryDirectory() as tmp:
            items = [
                {"id": f"s_{i}", "tokens": ["A", "B", "C", "D"], "sentence": "A B C D"}
                for i in range(10)
            ]
            gold = [[((0,), (2,), "NEG")] for _ in range(10)]
            pred_strong = [[((0,), (2,), "NEG")] if i < 9 else [] for i in range(10)]
            pred_weak = [[((0,), (2,), "NEG")] if i < 2 else [] for i in range(10)]

            p_a = loader.save_predictions_jsonl(os.path.join(tmp, "a.jsonl"), items, gold, pred_strong)
            p_b = loader.save_predictions_jsonl(os.path.join(tmp, "b.jsonl"), items, gold, pred_weak)

            prov_path = os.path.join(tmp, "prov.jsonl")
            with open(prov_path, "w", encoding="utf-8") as pf:
                for i in range(10):
                    pf.write(json.dumps({"split": "test", "line_idx": i, "parent_id": f"doc_{i // 2}"}) + "\n")

            rep = boot.run_bootstrap_analysis(
                systems={"Strong": p_a, "Weak": p_b},
                pairs=[("Strong", "Weak")],
                groups={"StrongGroup": [p_a, p_a]},
                provenance_path=prov_path,
                n_bootstrap=200,
                seed=42,
            )
            self.assertEqual(rep["sentence_level"]["n_units"], 10)
            self.assertEqual(rep["cluster_level"]["n_units"], 5)
            test_res = rep["sentence_level"]["paired_tests"]["Strong vs Weak"]["Triplet_Strict_Match"]
            self.assertGreater(test_res["delta"], 50.0)
            self.assertLess(test_res["p_koehn_a_gt_b"], 0.05)

            md = boot.render_markdown_report(rep)
            tex = boot.render_latex_table(rep)
            self.assertIn("StrongGroup", md)
            self.assertIn(r"\begin{tabular}", tex)

    def test_llm_few_shot_selection_and_eval_alignment(self):
        frozen_train = os.path.join(ROOT_DIR, "data", "processed", "aste_frozen_real_only", "train_triplets.txt")
        frozen_test = os.path.join(ROOT_DIR, "data", "processed", "aste_frozen_real_only", "test_triplets.txt")
        test_items = loader.load_semeval_v2_items(frozen_test)
        test_sents = {it["sentence"] for it in test_items}

        examples = llm_eval.select_few_shot_examples(5, frozen_train, forbidden_sentences=test_sents)
        self.assertEqual(len(examples), 5)
        pols = set()
        has_multi = False
        has_empty = False
        for ex in examples:
            self.assertNotIn(ex["sentence"], test_sents)
            trips = ex["triplets"]
            if not trips:
                has_empty = True
            if len(trips) >= 2:
                has_multi = True
            for t in trips:
                pols.add(t["polarity"])
        self.assertEqual(pols, {"NEG", "POS", "NEU"})
        self.assertTrue(has_multi)
        self.assertTrue(has_empty)

    def test_heuristic_semeval_v2_mode_produces_report_and_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, content in [
                ("train_triplets.txt", "Đường A ngập sâu .####[([0, 1], [2, 3], 'NEG')]\n"),
                ("dev_triplets.txt", "Đường A ngập sâu .####[([0, 1], [2, 3], 'NEG')]\n"),
                ("test_triplets.txt", "Đường A ngập sâu .####[([0, 1], [2, 3], 'NEG')]\n"),
            ]:
                with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
                    f.write(content)
            rpt_path = os.path.join(tmp, "heur_metrics.json")
            pred_path = os.path.join(tmp, "heur_preds.jsonl")
            rep = heur_eval.run_semeval_v2_heuristic_evaluation(
                data_dir=tmp,
                output_report=rpt_path,
                save_predictions=pred_path,
                save_semeval_txt="AUTO",
            )
            self.assertEqual(rep["Triplet_Strict_Match"]["F1"], 100.0)
            self.assertEqual(rep["Opinion_Span_IoU_50"]["F1"], 100.0)
            self.assertIn("train_time", rep)
            self.assertIn("seed", rep)
            self.assertTrue(os.path.isfile(rpt_path))
            self.assertTrue(os.path.isfile(pred_path))
            txt_path = os.path.join(tmp, "heur_test_pred.txt")
            self.assertTrue(os.path.isfile(txt_path))
            reloaded = loader.load_semeval_v2_items(txt_path)
            self.assertEqual(len(reloaded), 1)
            self.assertEqual(reloaded[0]["semeval_triplets"], [((0, 1), (2, 3), "NEG")])

    def test_opinion_span_iou50_and_semeval_txt_roundtrip(self):
        gold = [[((0, 1), (3, 4), "NEG")], []]
        pred = [[((0, 1), (3, 4, 5), "NEG")], []]
        m = loader.compute_semeval_v2_metrics(gold, pred)
        self.assertEqual(m["Opinion_Span"]["F1"], 0.0)
        self.assertEqual(m["Opinion_Span_IoU_50"]["F1"], 100.0)
        self.assertEqual(m["Aspect_Span_IoU_50"]["F1"], 100.0)
        with tempfile.TemporaryDirectory() as tmp:
            items = [
                {"tokens": ["Đường", "A", "đang", "ngập", "sâu", "lắm"], "sentence": "Đường A đang ngập sâu lắm"},
                {"tokens": ["Quảng", "cáo"], "sentence": "Quảng cáo"},
            ]
            out_txt = os.path.join(tmp, "run_test_pred.txt")
            loader.save_semeval_v2_predictions_txt(out_txt, items, pred)
            with open(out_txt, "r", encoding="utf-8") as f:
                lines = [l.rstrip("\n") for l in f]
            self.assertEqual(len(lines), 2)
            self.assertEqual(lines[0], "Đường A đang ngập sâu lắm####[([0, 1], [3, 4, 5], 'NEG')]")
            self.assertEqual(lines[1], "Quảng cáo####[]")
            reloaded = loader.load_semeval_v2_items(out_txt)
            self.assertEqual(reloaded[0]["semeval_triplets"], pred[0])
            self.assertEqual(reloaded[1]["semeval_triplets"], [])


if __name__ == "__main__":
    unittest.main()
