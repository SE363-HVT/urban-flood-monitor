#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tests/test_iaa_round_tooling.py
--------------------------------------------------------------------------------
Unit and integrity tests for the 4-round IAA pilot sampling, round IAA metrics
computation, disagreement CSV export, and Step-2 Anti-Greedy queue extraction.
"""

import csv
import json
import os
import tempfile
import unittest

from scripts.dataset.compute_iaa_round import (
    compute_round_iaa,
    load_and_validate_annotations,
    resolve_annotator_file,
    write_annotator_csv,
    write_disagreements_csv,
)

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestIAARoundTooling(unittest.TestCase):
    def test_perfect_agreement_passes_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            blind_rows = [
                {"pilot_id": "R1_001", "record_id": "m1", "text": "Đường Mã Lò ngập sâu nửa mét ."},
                {"pilot_id": "R1_002", "record_id": "m2", "text": "Đường Huỳnh Tấn Phát nước rút nhanh ."},
                {"pilot_id": "R1_003", "record_id": "m3", "text": "Cảnh báo sông Sài Gòn vượt báo động 3 ."},
                {"pilot_id": "R1_004", "record_id": "m4", "text": "Quảng cáo bán máy bơm giá rẻ Hà Nội ."},
            ]
            lines = [
                "Đường Mã Lò ngập sâu nửa mét .####[([1, 2], [3, 4, 5, 6], 'NEG')]",
                "Đường Huỳnh Tấn Phát nước rút nhanh .####[([1, 2, 3], [4, 5, 6], 'POS')]",
                "Cảnh báo sông Sài Gòn vượt báo động 3 .####[([2, 3, 4], [5, 6, 7, 8], 'NEU')]",
                "Quảng cáo bán máy bơm giá rẻ Hà Nội .####[]",
            ]
            fa = os.path.join(tmp, "a.txt")
            fb = os.path.join(tmp, "b.txt")
            with open(fa, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            with open(fb, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")

            ann_a = load_and_validate_annotations(fa, "thuan")
            ann_b = load_and_validate_annotations(fb, "hung")
            metrics, diffs = compute_round_iaa(ann_a, ann_b, blind_rows=blind_rows)

            self.assertEqual(len(diffs), 0)
            self.assertEqual(metrics["sentence_exact_agreement"]["pct"], 100.0)
            self.assertEqual(metrics["triplet_strict"]["f1"], 100.0)
            self.assertEqual(metrics["opinion_span_iou_50"]["f1"], 100.0)
            self.assertEqual(metrics["empty_rejection_kappa"]["kappa"], 1.0)
            self.assertEqual(metrics["polarity_kappa_iou50_matched"]["kappa"], 1.0)
            self.assertTrue(metrics["certification_gate"]["all_passed"])

    def test_disagreement_classification_and_csv_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            blind_rows = [
                {"pilot_id": "R1_001", "record_id": "m1", "text": "Đường Mã Lò nước ngập sâu nửa mét ."},
                {"pilot_id": "R1_002", "record_id": "m2", "text": "Sông Sài Gòn vượt báo động 3 ."},
                {"pilot_id": "R1_003", "record_id": "m3", "text": "Quảng cáo máy bơm Hà Nội ."},
            ]
            # Line 1: near-miss opinion boundary ("nước ngập sâu nửa mét" vs "ngập sâu nửa mét" -> IoU=4/5=0.80)
            # Line 2: polarity diff (NEU vs NEG)
            # Line 3: empty vs non-empty
            lines_a = [
                "Đường Mã Lò nước ngập sâu nửa mét .####[([1, 2], [3, 4, 5, 6, 7], 'NEG')]",
                "Sông Sài Gòn vượt báo động 3 .####[([0, 1, 2], [3, 4, 5, 6], 'NEU')]",
                "Quảng cáo máy bơm Hà Nội .####[]",
            ]
            lines_b = [
                "Đường Mã Lò nước ngập sâu nửa mét .####[([1, 2], [4, 5, 6, 7], 'NEG')]",
                "Sông Sài Gòn vượt báo động 3 .####[([0, 1, 2], [3, 4, 5, 6], 'NEG')]",
                "Quảng cáo máy bơm Hà Nội .####[([4, 5], [2, 3], 'NEU')]",
            ]
            fa = os.path.join(tmp, "a.txt")
            fb = os.path.join(tmp, "b.txt")
            with open(fa, "w", encoding="utf-8") as f:
                f.write("\n".join(lines_a) + "\n")
            with open(fb, "w", encoding="utf-8") as f:
                f.write("\n".join(lines_b) + "\n")

            ann_a = load_and_validate_annotations(fa, "thuan")
            ann_b = load_and_validate_annotations(fb, "hung")
            metrics, diffs = compute_round_iaa(ann_a, ann_b, blind_rows=blind_rows)

            self.assertEqual(len(diffs), 3)
            cats = [d["diff_category"] for d in diffs]
            self.assertEqual(cats, ["OPINION_BOUNDARY_NEAR_MISS", "POLARITY_DIFF", "EMPTY_VS_NONEMPTY"])
            self.assertGreater(metrics["opinion_span_iou_50"]["f1"], metrics["opinion_span_strict"]["f1"])
            self.assertFalse(metrics["certification_gate"]["all_passed"])

            csv_path = os.path.join(tmp, "diff.csv")
            write_disagreements_csv(csv_path, diffs, "thuan", "hung")
            with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 3)
            self.assertEqual(rows[0]["pilot_id"], "R1_001")
            self.assertIn("Mã Lò", rows[0]["thuan_readable"])

    def test_rejects_text_mutation_and_invalid_spans(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_overlap = os.path.join(tmp, "overlap.txt")
            with open(bad_overlap, "w", encoding="utf-8") as f:
                f.write("Đường Mã Lò ngập sâu .####[([1, 2, 3], [3, 4], 'NEG')]\n")
            with self.assertRaises(ValueError):
                load_and_validate_annotations(bad_overlap, "bad")

            bad_noncontig = os.path.join(tmp, "noncontig.txt")
            with open(bad_noncontig, "w", encoding="utf-8") as f:
                f.write("Đường Mã Lò ngập sâu .####[([1, 3], [4], 'NEG')]\n")
            with self.assertRaises(ValueError):
                load_and_validate_annotations(bad_noncontig, "bad")

    def test_generated_pilot_and_queues_integrity(self):
        manifest_path = os.path.join(ROOT_DIR, "data", "audit", "iaa_4rounds", "pilot_manifest.json")
        self.assertTrue(os.path.exists(manifest_path))
        with open(manifest_path, "r", encoding="utf-8") as f:
            pm = json.load(f)

        self.assertEqual(pm["total_pilot_sentences"], 400)
        seen_ids = set()
        expected_sizes = {"round_1": 100, "round_2": 100, "round_3": 100, "round_4": 100}
        for r_name, exp_n in expected_sizes.items():
            r_info = pm["rounds"][r_name]
            self.assertEqual(r_info["n_sentences"], exp_n)
            self.assertGreaterEqual(r_info["anti_greedy_hard_pct"], 35.0)
            if r_name in ("round_1", "round_2", "round_3"):
                self.assertNotIn("test", r_info["split_breakdown"])
            else:
                self.assertEqual(r_info["split_breakdown"], {"test": 25, "dev": 15, "train": 60})
            round_dir = os.path.join(ROOT_DIR, "data", "audit", "iaa_4rounds", r_name)
            self.assertTrue(os.path.isdir(os.path.join(round_dir, "thuan")))
            self.assertTrue(os.path.isdir(os.path.join(round_dir, "hung")))
            blind_file = os.path.join(ROOT_DIR, r_info["blind_input_path"])
            with open(blind_file, "r", encoding="utf-8") as bf:
                lines = [json.loads(line) for line in bf if line.strip()]
            self.assertEqual(len(lines), exp_n)
            for item in lines:
                # Strictly blind: ONLY pilot_id, record_id, text
                self.assertEqual(set(item.keys()), {"pilot_id", "record_id", "text"})
                self.assertNotIn(item["record_id"], seen_ids)
                seen_ids.add(item["record_id"])
        self.assertEqual(len(seen_ids), 400)

        q_manifest_path = os.path.join(
            ROOT_DIR, "data", "audit", "v2_reannotation", "queues", "queue_manifest.json"
        )
        self.assertTrue(os.path.exists(q_manifest_path))
        with open(q_manifest_path, "r", encoding="utf-8") as f:
            qm = json.load(f)
        self.assertEqual(qm["total_flagged_real"], 1432)
        self.assertEqual(qm["queues"]["test_double_check"]["count"], 118)
        self.assertEqual(qm["queues"]["dev_double_check"]["count"], 146)
        self.assertEqual(qm["queues"]["train_part1_thuan"]["count"], 584)
        self.assertEqual(qm["queues"]["train_part2_hung"]["count"], 584)
        for sub in ("thuan", "hung", "adjudicated"):
            self.assertTrue(
                os.path.isdir(os.path.join(ROOT_DIR, "data", "audit", "v2_reannotation", sub))
            )

    def test_resolve_annotator_file_prefers_nested_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            nested_dir = os.path.join(tmp, "thuan")
            os.makedirs(nested_dir, exist_ok=True)
            nested_file = os.path.join(nested_dir, "r1_thuan.txt")
            flat_file = os.path.join(tmp, "r1_thuan.txt")
            with open(flat_file, "w", encoding="utf-8") as f:
                f.write("flat\n")
            self.assertEqual(resolve_annotator_file(None, tmp, "r1", "thuan"), flat_file)
            with open(nested_file, "w", encoding="utf-8") as f:
                f.write("nested\n")
            self.assertEqual(resolve_annotator_file(None, tmp, "r1", "thuan"), nested_file)
            with self.assertRaises(FileNotFoundError):
                resolve_annotator_file(None, tmp, "r1", "hung")

    def test_write_annotator_csv_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            blind_rows = [
                {"pilot_id": "R1_001", "record_id": "m1", "text": "Đường Mã Lò ngập sâu ."},
                {"pilot_id": "R1_002", "record_id": "m2", "text": "Quảng cáo bán máy bơm ."},
            ]
            ann_path = os.path.join(tmp, "r1_thuan.txt")
            with open(ann_path, "w", encoding="utf-8") as f:
                f.write("Đường Mã Lò ngập sâu .####[([1, 2], [3, 4], 'NEG')]\n")
                f.write("Quảng cáo bán máy bơm .####[]\n")
            ann = load_and_validate_annotations(ann_path, "thuan")
            csv_path = os.path.join(tmp, "r1_thuan.csv")
            write_annotator_csv(csv_path, ann, blind_rows, "thuan", "2026-12-25", "v2.1")

            with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                expected_cols = [
                    "ma_mau",
                    "record_id",
                    "nguoi_gan",
                    "text",
                    "nhan_doc_duoc",
                    "nhan_semeval_v2",
                    "ngay_gan",
                    "phien_ban_guideline",
                ]
                self.assertEqual(reader.fieldnames, expected_cols)
                rows = list(reader)
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["ma_mau"], "R1_001")
            self.assertEqual(rows[0]["nguoi_gan"], "thuan")
            self.assertEqual(rows[0]["ngay_gan"], "2026-12-25")
            self.assertEqual(rows[0]["phien_ban_guideline"], "v2.1")
            self.assertIn("Mã Lò", rows[0]["nhan_doc_duoc"])
            self.assertEqual(rows[1]["nhan_doc_duoc"], "[]")


if __name__ == "__main__":
    unittest.main()
