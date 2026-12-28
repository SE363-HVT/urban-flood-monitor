# -*- coding: utf-8 -*-
"""Unit & end-to-end smoke tests for Task H-A2: BiLSTM-CRF ASTE and PhoBERT+BARTpho Ensemble."""

import json
import os
import sys
import tempfile
import unittest

import torch

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from AI.adapters.semeval_v2_loader import load_semeval_v2_items, save_semeval_v2_predictions_txt
from scripts.benchmarks import evaluate_ensemble_phobert_bartpho as ens
from scripts.training import train_bilstm_crf_aste as bilstm_crf


class BiLSTMCRFTests(unittest.TestCase):
    def test_crf_viterbi_recovers_forced_emissions_and_nll_is_positive(self):
        torch.manual_seed(0)
        crf = bilstm_crf.LinearChainCRF(num_tags=5)
        # Zero transitions so emissions dominate completely
        with torch.no_grad():
            crf.start_transitions.zero_()
            crf.end_transitions.zero_()
            crf.transitions.zero_()

        # Batch of 2 with lengths 4 and 2
        emissions = torch.full((2, 4, 5), -10.0)
        target_0 = [1, 2, 3, 0]
        target_1 = [0, 1, 0, 0]
        for t, tag in enumerate(target_0):
            emissions[0, t, tag] = 10.0
        for t, tag in enumerate(target_1):
            emissions[1, t, tag] = 10.0

        mask = torch.tensor([[True, True, True, True], [True, True, False, False]])
        tags = torch.tensor([target_0, target_1], dtype=torch.long)

        loss = crf.neg_log_likelihood(emissions, tags, mask)
        self.assertGreaterEqual(float(loss.item()), 0.0)
        decoded = crf.decode(emissions, mask)
        self.assertEqual(decoded[0], [1, 2, 3, 0])
        self.assertEqual(decoded[1], [0, 1])

    def test_extract_bio_spans_handles_contiguous_and_orphan_i_tags(self):
        # 0:O, 1:B-ASP, 2:I-ASP, 3:O, 4:I-OPN (orphan -> starts OPN), 5:I-OPN
        asps, opns = bilstm_crf.extract_bio_spans([0, 1, 2, 0, 4, 4])
        self.assertEqual(asps, [(1, 2)])
        self.assertEqual(opns, [(4, 5)])

    def test_bilstm_crf_end_to_end_smoke_exports_v2_contract(self):
        lines = [
            "Đường Nguyễn Hữu Cảnh ngập sâu 50cm .####[([0, 1, 2, 3], [4, 5, 6], 'NEG')]\n",
            "Hầm chui An Phú đã khô ráo .####[([0, 1, 2, 3], [5, 6], 'POS')]\n",
            "Khu vực Thảo Điền có nguy cơ ngập .####[([2, 3], [5, 6, 7], 'NEU')]\n",
            "Tin quảng cáo bán hàng hôm nay .####[]\n",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = os.path.join(tmp, "data")
            ckpt_dir = os.path.join(tmp, "ckpt")
            out_dir = os.path.join(tmp, "out")
            os.makedirs(data_dir)
            for split in ("train_triplets.txt", "dev_triplets.txt", "test_triplets.txt"):
                with open(os.path.join(data_dir, split), "w", encoding="utf-8") as f:
                    f.writelines(lines)

            rpt_path = os.path.join(out_dir, "bilstm_crf_smoke_metrics.json")
            dev_txt = os.path.join(out_dir, "bilstm_crf_smoke_dev_pred.txt")
            metrics = bilstm_crf.train_and_evaluate(
                data_dir=data_dir,
                output_report=rpt_path,
                checkpoints_dir=ckpt_dir,
                save_semeval_txt="AUTO",
                save_dev_pred_txt=dev_txt,
                save_predictions="AUTO",
                epochs=2,
                patience=2,
                batch_size=2,
                hidden_dim=32,
                word_emb_dim=16,
                seed=42,
                device_str="cpu",
            )
            self.assertIn("Triplet_Strict_Match", metrics)
            self.assertIn("Triplet_IoU_50", metrics)
            self.assertIn("Opinion_Span_IoU_50", metrics)
            self.assertIn("Polarity_Per_Class", metrics)
            self.assertIn("Empty_Samples", metrics)
            self.assertEqual(metrics["seed"], 42)
            self.assertGreaterEqual(metrics["train_time"], 0.0)

            test_txt = os.path.join(out_dir, "bilstm_crf_smoke_test_pred.txt")
            jsonl_p = os.path.join(out_dir, "bilstm_crf_smoke_predictions.jsonl")
            self.assertTrue(os.path.isfile(rpt_path))
            self.assertTrue(os.path.isfile(test_txt))
            self.assertTrue(os.path.isfile(dev_txt))
            self.assertTrue(os.path.isfile(jsonl_p))
            self.assertEqual(len(load_semeval_v2_items(test_txt)), 4)
            self.assertEqual(len(load_semeval_v2_items(dev_txt)), 4)


class EnsemblePhoBERTBARTphoTests(unittest.TestCase):
    def test_ensemble_improves_over_complementary_models_and_exports_contract(self):
        # 4 sentences where PhoBERT nails s0/s1 and hallucinates on s3,
        # while BARTpho nails s0/s2 and correctly leaves s3 empty.
        sents = [
            "Đường A ngập sâu lắm .",
            "Cầu B nước rút nhanh .",
            "Kênh C nguy cơ ngập .",
            "Quảng cáo hôm nay .",
        ]
        items = [{"sentence": s, "tokens": s.split()} for s in sents]
        gold = [
            [((0, 1), (2, 3), "NEG")],
            [((0, 1), (2, 3, 4), "POS")],
            [((0, 1), (2, 3, 4), "NEU")],
            [],
        ]
        phobert_pred = [
            [((0, 1), (2, 3), "NEG")],
            [((0, 1), (2, 3, 4), "POS")],
            [],
            [((0, 1), (2, 3), "NEG")],  # false positive on empty
        ]
        bartpho_pred = [
            [((0, 1), (2, 3, 4), "NEG")],  # IoU=2/3 >= 0.50 overlap on opinion
            [],
            [((0, 1), (2, 3, 4), "NEU")],
            [],
        ]

        with tempfile.TemporaryDirectory() as tmp:
            dev_gold = os.path.join(tmp, "dev_triplets.txt")
            test_gold = os.path.join(tmp, "test_triplets.txt")
            p_dev = os.path.join(tmp, "p_dev.txt")
            b_dev = os.path.join(tmp, "b_dev.txt")
            p_test = os.path.join(tmp, "p_test.txt")
            b_test = os.path.join(tmp, "b_test.txt")

            for path, data in [
                (dev_gold, gold),
                (test_gold, gold),
                (p_dev, phobert_pred),
                (b_dev, bartpho_pred),
                (p_test, phobert_pred),
                (b_test, bartpho_pred),
            ]:
                save_semeval_v2_predictions_txt(path, items, data)

            out_report = os.path.join(tmp, "ensemble_phobert_bartpho_metrics.json")
            rep = ens.tune_and_evaluate_ensemble(
                dev_gold_path=dev_gold,
                test_gold_path=test_gold,
                phobert_dev_pred_path=p_dev,
                bartpho_dev_pred_path=b_dev,
                phobert_test_pred_path=p_test,
                bartpho_test_pred_path=b_test,
                output_report=out_report,
                save_semeval_txt="AUTO",
                save_predictions="AUTO",
                save_all_strategies=True,
            )

            self.assertIn(rep["selected_strategy"], ("iou_voting_intersection", "union_confidence_rerank"))
            single_best = max(
                rep["strategy_comparison"]["single_phobert"]["test_metrics"]["Triplet_Strict_Match"]["F1"],
                rep["strategy_comparison"]["single_bartpho"]["test_metrics"]["Triplet_Strict_Match"]["F1"],
            )
            self.assertGreaterEqual(rep["Triplet_Strict_Match"]["F1"], single_best)
            self.assertTrue(os.path.isfile(out_report))
            self.assertTrue(os.path.isfile(os.path.join(tmp, "ensemble_phobert_bartpho_test_pred.txt")))
            self.assertTrue(os.path.isfile(os.path.join(tmp, "ensemble_phobert_bartpho_predictions.jsonl")))
            self.assertEqual(
                len(load_semeval_v2_items(os.path.join(tmp, "ensemble_phobert_bartpho_test_pred.txt"))),
                4,
            )


if __name__ == "__main__":
    unittest.main()
