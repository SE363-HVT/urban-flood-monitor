#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit tests for scripts/eval/error_analysis_aste.py (E1-E6 taxonomy, invariants, slices, paired bootstrap)."""

import contextlib
import io
import json
import sys
import tempfile
from unittest.mock import patch
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.eval.error_analysis_aste import (
    ERROR_BUCKETS,
    main,
    analyze_predictions,
    classify_sentence_errors,
    compute_sentence_stats,
    paired_bootstrap_compare,
    parse_semeval_line,
)


class TestErrorAnalysisASTE(unittest.TestCase):
    def test_e1_aspect_boundary_and_missing(self):
        toks = "cầu Bình Triệu và đường Mã Lò ngập sâu".split()
        # Gold has 2 aspects: cầu Bình Triệu (0,1,2) + Mã Lò (5,6), opinion ngập sâu (7,8)
        gold = [((0, 1, 2), (7, 8), "NEG"), ((5, 6), (7, 8), "NEG")]
        # Pred drops 'cầu' -> (1,2) [aspect boundary drift] and completely misses Mã Lò [missed fn]
        pred = [((1, 2), (7, 8), "NEG")]
        evs, _ = classify_sentence_errors(0, toks, gold, pred)
        self.assertEqual([e["bucket"] for e in evs], ["E1", "E1"])
        self.assertEqual(sum(e["fn_count"] for e in evs), 2)
        self.assertEqual(sum(e["fp_count"] for e in evs), 1)

    def test_e2_opinion_boundary_drift(self):
        toks = "Đường Phan Huy Ích đang ngập sâu".split()
        gold = [((1, 2, 3), (5, 6), "NEG")]
        pred = [((1, 2, 3), (4, 5, 6), "NEG")]  # IoU = 2/3 >= 0.50
        evs, _ = classify_sentence_errors(0, toks, gold, pred)
        self.assertEqual(len(evs), 1)
        self.assertEqual(evs[0]["bucket"], "E2")

    def test_e3_comma_truncation(self):
        toks = "Đường Mã Lò ngập sâu hơn 50cm , xe chết máy la liệt".split()
        gold = [((1, 2), (3, 4, 5, 6), "NEG")]  # ngập sâu hơn 50cm
        pred = [((1, 2), (3,), "NEG")]          # truncated to 1 tok -> IoU = 1/4 = 0.25 < 0.50
        evs, _ = classify_sentence_errors(0, toks, gold, pred)
        self.assertEqual(len(evs), 1)
        self.assertEqual(evs[0]["bucket"], "E3")
        self.assertEqual(evs[0]["subtype"], "comma_clause_severe_drift")

    def test_e4_multi_triplet_pairing_mismatch(self):
        toks = "Đường A ngập sâu còn đường B đã rút nước".split()
        gold = [((0, 1), (2, 3), "NEG"), ((5, 6), (7, 8, 9), "POS")]
        # Swapped pairing: A with 'đã rút nước', B with 'ngập sâu'
        pred = [((0, 1), (7, 8, 9), "POS"), ((5, 6), (2, 3), "NEG")]
        evs, _ = classify_sentence_errors(0, toks, gold, pred)
        self.assertEqual([e["bucket"] for e in evs], ["E4", "E4"])
        self.assertEqual(sum(e["fn_count"] for e in evs), 2)
        self.assertEqual(sum(e["fp_count"] for e in evs), 2)

    def test_e5_polarity_confusion_and_matrix(self):
        toks = "TP.HCM có nguy cơ ngập sâu".split()
        gold = [((0,), (2, 3, 4, 5), "NEU")]
        pred = [((0,), (2, 3, 4, 5), "NEG")]
        evs, ppairs = classify_sentence_errors(0, toks, gold, pred)
        self.assertEqual(len(evs), 1)
        self.assertEqual(evs[0]["bucket"], "E5")
        self.assertEqual(ppairs, [("NEU", "NEG")])

    def test_e6_empty_hallucination_and_missed(self):
        toks1 = "Bán nhà Bình Thạnh không ngập".split()
        evs1, _ = classify_sentence_errors(0, toks1, [], [((2, 3), (4, 5), "POS")])
        self.assertEqual([e["bucket"] for e in evs1], ["E6"])
        self.assertEqual(evs1[0]["subtype"], "empty_hallucination_fp")

        toks2 = "Đường Trần Xuân Soạn ngập nặng".split()
        evs2, _ = classify_sentence_errors(1, toks2, [((1, 2, 3), (4, 5), "NEG")], [])
        self.assertEqual([e["bucket"] for e in evs2], ["E6"])
        self.assertEqual(evs2[0]["subtype"], "empty_missed_fn")

    def test_full_pipeline_invariants_and_paired_bootstrap(self):
        # Construct 20 sentences exercising exact matches and five error categories
        texts = []
        gold = []
        pred_better = []
        pred_worse = []
        for i in range(15):
            t = f"Đường số {i} ngập sâu lắm".split()
            texts.append(t)
            g = [((0, 1, 2), (3, 4), "NEG")]
            gold.append(g)
            pred_better.append(g)  # perfect
            pred_worse.append([((0, 1, 2), (3, 4, 5), "NEG")] if i < 10 else [])

        # Add 5 diverse errors to pred_better (E4 is tested separately)
        extra_cases = [
            ("cầu Bình Triệu ngập sâu", [((0, 1, 2), (3, 4), "NEG")], [((1, 2), (3, 4), "NEG")]),          # E1
            ("Đường A đang ngập sâu", [((0, 1), (3, 4), "NEG")], [((0, 1), (2, 3, 4), "NEG")]),           # E2
            ("Đường B ngập sâu lắm , kẹt", [((0, 1), (2, 3, 4), "NEG")], [((0, 1), (2,), "NEG")]),        # E3
            ("Đường C dự báo ngập", [((0, 1), (2, 3, 4), "NEU")], [((0, 1), (2, 3, 4), "NEG")]),          # E5
            ("Bán nhà không ngập", [], [((0, 1), (2, 3), "POS")]),                                         # E6
        ]
        for s, g, p in extra_cases:
            texts.append(s.split())
            gold.append(g)
            pred_better.append(p)
            pred_worse.append([])

        prov = [
            {"split": "test", "line_idx": i, "source_group": "news" if i % 2 == 0 else "social",
             "platform": "news" if i % 2 == 0 else "facebook", "has_artificial_prefix": (i % 3 == 0)}
            for i in range(len(texts))
        ]
        rep_a, arr_a = analyze_predictions(texts, gold, pred_better, provenance=prov, n_bootstrap=500, seed=42)
        _, arr_b = analyze_predictions(texts, gold, pred_worse, provenance=prov, n_bootstrap=500, seed=42)

        # Verify E1-E6 sum to 100.0%
        tax = rep_a["error_taxonomy_e1_e6"]
        self.assertAlmostEqual(tax["share_pct_sum"], 100.0, delta=0.05)
        self.assertEqual(sum(tax["buckets"][b]["error_events"] for b in ERROR_BUCKETS), tax["total_error_events"])
        self.assertEqual(rep_a["polarity_confusion_matrix_3x3"]["NEU"]["NEG"], 1)
        self.assertEqual(rep_a["polarity_confusion_matrix_3x3"]["NEG"]["NEG"], 16)  # 15 exact + E2

        # Verify all opinion length bins remain strictly bounded in [0, 100]
        for b, bd in rep_a["opinion_length_curve"].items():
            for mode in ("strict", "iou50"):
                self.assertGreaterEqual(bd[mode]["precision"], 0.0)
                self.assertLessEqual(bd[mode]["precision"], 100.0)
                self.assertGreaterEqual(bd[mode]["recall"], 0.0)
                self.assertLessEqual(bd[mode]["recall"], 100.0)
                self.assertGreaterEqual(bd[mode]["f1"], 0.0)
                self.assertLessEqual(bd[mode]["f1"], 100.0)

        # Verify Paired Bootstrap detects pred_better >> pred_worse significantly (p < 0.01)
        pb = paired_bootstrap_compare(arr_a, arr_b, n_resamples=2000, seed=42)
        self.assertGreater(pb["metrics"]["triplet_strict_f1"]["delta_f1"], 50.0)
        self.assertTrue(pb["metrics"]["triplet_strict_f1"]["significant_0_01"])

    def test_parse_semeval_line(self):
        toks, trips = parse_semeval_line("Tại TP.HCM , đường ngập sâu .####[([1], [4, 5], 'NEG')]")
        self.assertEqual(len(toks), 7)
        self.assertEqual(trips, [((1,), (4, 5), "NEG")])


class TestReleaseASTE(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.rows = ["A ngập sâu####[([0],[1,2],'NEG')]", "B khô####[]"]
        self.gold = self.write("gold.txt", self.rows)

    def write(self, name, rows):
        path = self.base / name
        path.write_text("\n".join(rows), encoding="utf8")
        return str(path)

    def cli(self, pred, compare, *extra):
        args = ["aste", "--gold", self.gold, "--pred", pred, "--compare", compare,
                "--n-bootstrap", "50", "--markdown-out", str(self.base / "a.md"),
                "--out", str(self.base / "a.json"), *extra]
        with patch.object(sys, "argv", args), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            main()

    def test_invalid_both_roles(self):
        for rows in [self.rows[::-1], self.rows[:1], [], ["", *self.rows],
                     ["A ngập sâu####[([9999],[1],'NEG')]", self.rows[1]],
                     [self.rows[0].replace("NEG", "BAD"), self.rows[1]]]:
            bad = self.write("bad", rows)
            for pair in [(bad, self.gold), (self.gold, bad)]:
                with self.subTest(pair=pair, rows=rows), self.assertRaises(SystemExit) as exc:
                    self.cli(*pair)
                self.assertEqual(exc.exception.code, 2)
                self.assertFalse((self.base / "a.json").exists())

    def test_reject_malformed_rows(self):
        for item in ("[]", "[-1]", "[1,0]", "[0,2]", "[1,1]", "[True]", "[1.5]", "1", "['0']"):
            with self.subTest(item=item), self.assertRaises(ValueError):
                parse_semeval_line(f"a b c####[({item},[1],'POS')]")
        for row in ("abc", "####[]", "a####[", "a####{}", "a####[(0,1)]",
                    "a b####[([0],[1],'POS'),([0],[1],'POS')]"):
            with self.assertRaises(ValueError):
                parse_semeval_line(row)

    def test_matrix_threshold_and_symmetry(self):
        for pol in ("NEG", "NEU", "POS"):
            for span, expected in [((1,), [("NEG", pol)]), ((3,), [])]:
                _, pairs = classify_sentence_errors(0, list("abcd"), [((0,), (1,2), "NEG")], [((0,), span, pol)])
                self.assertEqual(pairs, expected)

    def test_bootstrap_known_differences(self):
        gold = [[((0,), (1,), "POS")]] * 10
        a = compute_sentence_stats(gold, gold)
        b = compute_sentence_stats(gold, [[] for _ in gold])
        for left, right, delta in [(a,a,0), (a,b,100), (b,a,-100)]:
            result = paired_bootstrap_compare(left, right, 10000, 42)["metrics"]["triplet_strict_f1"]
            self.assertEqual(result["delta_f1"], delta)
            self.assertEqual(result["delta_ci95"], [delta, delta])
            self.assertEqual(result["significant_0_05"], delta != 0)
            if not delta:
                self.assertEqual(result["p_value_two_sided"], 1)

    def test_paired_export(self):
        from PIL import Image
        self.cli(self.gold, self.write("b", ["A ngập sâu####[]", self.rows[1]]))
        report = json.loads((self.base / "a.json").read_bytes())
        self.assertEqual(report["error_reduction_e1_e6_vs_compare"]["E6"]["delta_events"], -1)
        md = (self.base / "a.md").read_text("utf8")
        for title in ("Bảng 7", "Bảng 8", "Hình 2", "50 lần lấy mẫu Bootstrap", "Đối chứng B"):
            self.assertIn(title, md)
        for name in ("a.fig2.png", "a.reference.fig2.png"):
            self.assertIn(name, md)
            with Image.open(self.base / name) as im:
                self.assertEqual(im.size, (2400, 1360))
                im.verify()

    def test_bad_parameters_and_path_collision(self):
        for flag, value in [("--out", self.gold), ("--seed", "-1"), ("--n-bootstrap", "0")]:
            with self.assertRaises(SystemExit):
                self.cli(self.gold, self.gold, flag, value)


if __name__ == "__main__":
    unittest.main()
