# -*- coding: utf-8 -*-
"""Unit tests for RadiNet paper-readiness diagnostics (IAA held-out, degenerate baselines, length buckets, KS tests)."""

import json
import os
import sys
import tempfile
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from AI.adapters import semeval_v2_loader as loader
from scripts.benchmarks import paper_diagnostics as diag


class OptimalPairsAndIdentityTests(unittest.TestCase):
    def test_optimal_matched_pairs_matches_global_metric_counts(self):
        gold = [
            ((0, 1), (2, 3, 4), "NEG"),
            ((6,), (7,), "POS"),
        ]
        pred = [
            ((0, 1), (2, 3, 4, 5), "NEG"),
            ((6,), (7,), "POS"),
        ]
        m = loader.compute_semeval_v2_metrics([gold], [pred])
        self.assertEqual(len(loader.optimal_triplet_matched_pairs(gold, pred, min_iou=1.0)), m["Triplet_Strict_Match"]["Correct"])
        self.assertEqual(len(loader.optimal_triplet_matched_pairs(gold, pred, min_iou=0.50)), m["Triplet_IoU_50"]["Correct"])
        self.assertEqual(len(loader.optimal_triplet_matched_pairs(gold, pred, min_iou=0.0)), m["Triplet_Relaxed_Overlap"]["Correct"])

    def test_sentence_identity_counts_all_and_non_empty(self):
        ref = [
            [((0,), (1,), "NEG")],
            [],
            [((0, 1), (2,), "POS")],
        ]
        hyp = [
            [((0,), (1,), "NEG")],
            [],
            [((0,), (2,), "POS")],
        ]
        ident = diag.compute_sentence_identity(ref, hyp)
        self.assertEqual(ident["exact_sentences"], 2)
        self.assertEqual(ident["total_sentences"], 3)
        self.assertAlmostEqual(ident["identity_pct"], 66.67, places=2)
        self.assertEqual(ident["non_empty_exact"], 1)
        self.assertEqual(ident["non_empty_total"], 2)


class DegenerateAndLengthBucketTests(unittest.TestCase):
    def test_degenerate_whole_sentence_inflates_relaxed_more_than_iou50(self):
        with tempfile.TemporaryDirectory() as tmp:
            test_file = os.path.join(tmp, "test_triplets.txt")
            with open(test_file, "w", encoding="utf-8") as f:
                # Aspect length 2, Opinion length 6
                f.write("Đường Nguyễn_Hữu_Cảnh ngập lênh_láng không thoát nước được .####[([0, 1], [2, 3, 4, 5, 6, 7], 'NEG')]\n")
                f.write("Cầu Bình_Lợi kẹt xe cứng_ngắc suốt buổi sáng .####[([0, 1], [2, 3, 4, 5, 6, 7], 'NEG')]\n")
            res = diag.compute_degenerate_baselines_calibration(test_file, {})
            ws = res["Degenerate_WholeSent_NEG"]
            self.assertEqual(ws["Strict_F1"], 0.0)
            self.assertEqual(ws["IoU_50_F1"], 0.0)
            self.assertGreater(ws["Relaxed_F1"], 80.0)
            self.assertGreater(res["Degenerate_OracleAsp_Rest_NEG"]["IoU_50_F1"], 0.0)

    def test_opinion_length_buckets_totals_and_prf(self):
        with tempfile.TemporaryDirectory() as tmp:
            items = [
                {"id": "s0", "tokens": [f"t{i}" for i in range(12)], "sentence": " ".join(f"t{i}" for i in range(12))},
                {"id": "s1", "tokens": [f"w{i}" for i in range(12)], "sentence": " ".join(f"w{i}" for i in range(12))},
            ]
            # Gold spans: len 2 (1-2), len 3 (3-4), len 6 (5-7), len 9 (8+)
            gold = [
                [((0,), (1, 2), "NEG"), ((3,), (4, 5, 6), "POS")],
                [((0,), (1, 2, 3, 4, 5, 6), "NEG"), ((0,), (1, 2, 3, 4, 5, 6, 7, 8, 9), "NEU")],
            ]
            pred = [
                [((0,), (1, 2), "NEG"), ((3,), (4, 5), "POS")],
                [((0,), (1, 2, 3, 4, 5, 6), "NEG")],
            ]
            p_path = loader.save_predictions_jsonl(os.path.join(tmp, "sys.jsonl"), items, gold, pred)
            out = diag.compute_opinion_length_buckets({"Sys": p_path})
            self.assertEqual(out["total_gold_triplets"], 4)
            sys_m = out["systems"]["Sys"]
            self.assertEqual(sys_m["1-2"]["Strict"]["F1"], 66.67)  # 1 pred matched len 2, plus 1 pred len 2 unmatched -> P=50, R=100 -> F1=66.67
            self.assertEqual(sys_m["5-7"]["Strict"]["F1"], 100.0)
            self.assertEqual(sys_m["8+"]["Strict"]["F1"], 0.0)
            self.assertEqual(sys_m["3-4"]["IoU_50"]["Correct_R"], 1)


class HeldoutAndSourceStatsTests(unittest.TestCase):
    def test_prepare_heldout_and_source_distributions_and_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            real_dir = os.path.join(tmp, "real")
            all_dir = os.path.join(tmp, "all")
            audit_dir = os.path.join(tmp, "audit")
            pre_test = os.path.join(tmp, "old_test.txt")
            os.makedirs(real_dir)
            os.makedirs(all_dir)
            os.makedirs(audit_dir)

            # Train item overlaps IAA[0]; Dev overlaps IAA[1] (hashtag stripped); Test overlaps IAA[2]
            tr_line = "Đường A ngập sâu .####[([0, 1], [2, 3], 'NEG')]\n"
            dv_line = "Đường B ngập nhẹ .####[([0, 1], [2, 3], 'NEU')]\n"
            te_line = "Đường C khô ráo sạch sẽ rồi .####[([0, 1], [2, 3, 4, 5, 6], 'POS')]\n"
            syn_line = "Đường D rất ngập sâu kinh khủng .####[([0, 1], [2, 3, 4, 5], 'NEG')]\n"

            for fname, txt in [("train_triplets.txt", tr_line), ("dev_triplets.txt", dv_line), ("test_triplets.txt", te_line)]:
                with open(os.path.join(real_dir, fname), "w", encoding="utf-8") as f:
                    f.write(txt)
            with open(os.path.join(all_dir, "train_triplets.txt"), "w", encoding="utf-8") as f:
                f.write(tr_line + syn_line)
            for fname, txt in [("dev_triplets.txt", dv_line), ("test_triplets.txt", te_line)]:
                with open(os.path.join(all_dir, fname), "w", encoding="utf-8") as f:
                    f.write(txt)
            with open(pre_test, "w", encoding="utf-8") as f:
                f.write("Đường C khô ráo sạch sẽ rồi . #src####[([0, 1], [2, 3, 4, 5, 6], 'POS')]\n")

            prov_rows_real = [
                {"split": "train", "line_idx": 0, "source_group": "news"},
                {"split": "dev", "line_idx": 0, "source_group": "social"},
                {"split": "test", "line_idx": 0, "source_group": "news", "stripped_hashtags": ["#src"], "bare_hash_before_span": []},
            ]
            with open(os.path.join(real_dir, "provenance_metadata.jsonl"), "w", encoding="utf-8") as f:
                for r in prov_rows_real:
                    f.write(json.dumps(r) + "\n")
            prov_rows_all = [
                {"split": "train", "line_idx": 0, "source_group": "news"},
                {"split": "train", "line_idx": 1, "source_group": "synthetic_phase4"},
                {"split": "dev", "line_idx": 0, "source_group": "social"},
                {"split": "test", "line_idx": 0, "source_group": "news", "stripped_hashtags": ["#src"], "bare_hash_before_span": []},
            ]
            with open(os.path.join(all_dir, "provenance_metadata.jsonl"), "w", encoding="utf-8") as f:
                for r in prov_rows_all:
                    f.write(json.dumps(r) + "\n")

            a1_txt = tr_line + "Đường B ngập nhẹ . #tag####[([0, 1], [2, 3], 'NEU')]\n" + te_line
            a2_txt = tr_line + "Đường B ngập nhẹ . #tag####[([0, 1], [2, 3], 'NEU')]\n" + "Đường C khô ráo sạch sẽ rồi .####[([0, 1], [2, 3], 'POS')]\n"
            with open(os.path.join(audit_dir, "audit_200_gold.txt"), "w", encoding="utf-8") as f:
                f.write(a1_txt)
            with open(os.path.join(audit_dir, "iaa_200_pass2.txt"), "w", encoding="utf-8") as f:
                f.write(a2_txt)
            with open(os.path.join(audit_dir, "audit_200_manifest.json"), "w", encoding="utf-8") as f:
                json.dump(
                    {"records": [
                        {"sample_id": "A0", "source_group": "news"},
                        {"sample_id": "A1", "source_group": "social"},
                        {"sample_id": "A2", "source_group": "news"},
                    ]},
                    f,
                )

            out_dir = os.path.join(tmp, "diag")
            heldout = diag.prepare_heldout_iaa_artifacts(real_dir, audit_dir, out_dir)
            self.assertEqual(heldout["split_counts"], {"train_excluded": 1, "dev": 1, "test": 1})

            test_items = loader.load_semeval_v2_items(os.path.join(real_dir, "test_triplets.txt"))
            p_test = loader.save_predictions_jsonl(
                os.path.join(tmp, "p.jsonl"),
                [{"id": "t0", "tokens": test_items[0]["tokens"], "sentence": test_items[0]["sentence"]}],
                [test_items[0]["semeval_triplets"]],
                [test_items[0]["semeval_triplets"]],
            )
            sys_map = {"ToyModel": p_test}
            rep = {
                "iaa": diag.compute_iaa_diagnostics(heldout, sys_map, None),
                "degenerate_calibration": diag.compute_degenerate_baselines_calibration(os.path.join(real_dir, "test_triplets.txt"), sys_map),
                "opinion_length_buckets": diag.compute_opinion_length_buckets(sys_map),
                "source_length_distributions": diag.compute_source_length_distributions(all_dir),
                "stage0_test_decomposition": diag.compute_stage0_test_decomposition(pre_test, real_dir, sys_map),
            }
            self.assertEqual(rep["stage0_test_decomposition"]["subset_counts"]["Retained_HashtagStripped"], 1)
            md = diag.render_markdown_report(rep)
            tex = diag.render_latex_tables(rep)
            self.assertIn("Degenerate_WholeSent_NEG", md)
            self.assertIn(r"\begin{tabular}", tex)


if __name__ == "__main__":
    unittest.main()
