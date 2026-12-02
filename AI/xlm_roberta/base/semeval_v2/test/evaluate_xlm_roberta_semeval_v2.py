#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI/xlm_roberta/base/semeval_v2/test/evaluate_xlm_roberta_semeval_v2.py
--------------------------------------------------------------------------------
Comprehensive Evaluation Script for XLM-RoBERTa Base on SemEval v2 Test Split.
Evaluates:
  1. Strict Triplet Exact Match (F1, Precision, Recall)
  2. Aspect Boundary Extraction (F1, Precision, Recall)
  3. Opinion Boundary Extraction (F1, Precision, Recall)
  4. Macro & Per-class Sentiment Polarity F1 (NEG, POS, NEU)
"""

import os
import sys
import json
import argparse
from typing import List, Dict, Tuple, Set

try:
    import setproctitle
    setproctitle.setproctitle("python")
except Exception:
    pass

import torch
from torch.utils.data import DataLoader
from transformers import AutoTokenizer

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_DIR = SCRIPT_DIR
SEMEVAL_DIR = os.path.dirname(TEST_DIR)

def get_project_root():
    curr = os.path.abspath(SCRIPT_DIR)
    while curr != os.path.dirname(curr):
        if os.path.exists(os.path.join(curr, ".git")) or os.path.exists(os.path.join(curr, "data")):
            return curr
        curr = os.path.dirname(curr)
    return "/home/counting/Workspaces/ryan/RadiNet"

PROJECT_ROOT = get_project_root()
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

FINETUNE_DIR = os.path.join(SEMEVAL_DIR, "finetune")
if FINETUNE_DIR not in sys.path:
    sys.path.insert(0, FINETUNE_DIR)

from AI.adapters.semeval_v2_loader import DEFAULT_ASTE_V3_TEST_FILE, compute_semeval_v2_metrics, resolve_test_file
from train_xlm_roberta_semeval_v2 import (
    XLMRobertaForSemEvalASTE,
    SemEvalXLMRobertaASTEDataset,
    semeval_collate_fn,
    ID2TAG,
    POLARITY2ID,
    ID2POLARITY
)


def compute_span_metrics(gold_spans: List[Set[Tuple[int, ...]]], pred_spans: List[Set[Tuple[int, ...]]]) -> Dict[str, float]:
    n_gold = sum(len(s) for s in gold_spans)
    n_pred = sum(len(s) for s in pred_spans)
    n_corr = sum(len(g & p) for g, p in zip(gold_spans, pred_spans))

    p = (n_corr / n_pred * 100) if n_pred > 0 else 0.0
    r = (n_corr / n_gold * 100) if n_gold > 0 else 0.0
    f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
    return {
        "Precision": round(p, 2),
        "Recall": round(r, 2),
        "F1": round(f1, 2),
        "Gold": n_gold,
        "Predicted": n_pred,
        "Correct": n_corr
    }


def evaluate(
    checkpoint_dir: str,
    test_file: str,
    device_str: str = "cuda",
    max_len: int = 256,
    version: str = None,
    output_report: str = None,
):
    device = torch.device(device_str if torch.cuda.is_available() and "cuda" in device_str else "cpu")
    weights_path = os.path.join(checkpoint_dir, "xlm_roberta_aste_weights.pt")

    if not os.path.exists(weights_path):
        raise FileNotFoundError(f"Missing weights checkpoint at: {weights_path}")

    print(f"Loading checkpoint from: {weights_path} on {device}...")
    tokenizer = AutoTokenizer.from_pretrained(checkpoint_dir)
    model = XLMRobertaForSemEvalASTE(model_name="xlm-roberta-base")
    model.load_state_dict(torch.load(weights_path, map_location=device, weights_only=False))
    model.to(device)
    model.eval()

    test_file = resolve_test_file(test_file)
    test_ds = SemEvalXLMRobertaASTEDataset(test_file, tokenizer, max_len=max_len)
    test_loader = DataLoader(
        test_ds,
        batch_size=16,
        shuffle=False,
        num_workers=2,
        pin_memory=True,
        collate_fn=semeval_collate_fn
    )

    print(f"Evaluating XLM-RoBERTa Base on {len(test_ds)} SemEval v2 test samples...")

    all_gold_list = []
    all_pred_list = []

    with torch.no_grad():
        for batch in test_loader:
            in_ids = batch["input_ids"].to(device, non_blocking=True)
            att_m = batch["attention_mask"].to(device, non_blocking=True)
            raw_batch = batch["raw_batch"]

            outputs = model(input_ids=in_ids, attention_mask=att_m)
            bio_logits = outputs["bio_logits"]
            pred_tags_batch = torch.argmax(bio_logits, dim=-1).cpu().tolist()

            encoder_out = outputs["sequence_output"]
            cls_out = encoder_out[:, 0, :]

            for b_idx, sample in enumerate(raw_batch):
                seq_len = len(sample["input_ids"])
                pred_tags = [ID2TAG[t] for t in pred_tags_batch[b_idx][:seq_len]]

                pred_triplets = model.predict_semeval_triplets(
                    sequence_output=encoder_out[b_idx],
                    cls_output=cls_out[b_idx],
                    predicted_tags=pred_tags,
                    tok2word=sample["tok2word"]
                )

                gold_triplets = [
                    (tuple(sorted(t[0])), tuple(sorted(t[1])), t[2].upper())
                    for t in sample.get("semeval_triplets", [])
                ]

                all_gold_list.append(gold_triplets)
                all_pred_list.append(pred_triplets)

    report = compute_semeval_v2_metrics(all_gold_list, all_pred_list)
    triplet_metrics = report["Triplet_Strict_Match"]
    aspect_metrics = report["Aspect_Span"]
    opinion_metrics = report["Opinion_Span"]
    macro_polarity_f1 = report["Macro_Polarity_F1"]
    pol_results = report["Polarity_Per_Class"]
    empty_metrics = report["Empty_Samples"]

    report_dir = os.path.join(TEST_DIR, "benchmark_reports")
    os.makedirs(report_dir, exist_ok=True)
    if version:
        report["checkpoint_version"] = version
    report_file = output_report or os.path.join(report_dir, "xlm_roberta_base_semeval_v2_report.json")
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    if version and not output_report:
        ver_report = os.path.join(report_dir, f"xlm_roberta_base_semeval_v2_report_{version}.json")
        with open(ver_report, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

    print("\n" + "=" * 68)
    print("🏆 BÁO CÁO ĐÁNH GIÁ XLM-ROBERTA BASE TRÊN SEMEVAL V2 TEST SPLIT")
    print("=" * 68)
    print(f"  • Triplet Strict Match F1 : {triplet_metrics['F1']:.2f}% (P: {triplet_metrics['Precision']:.2f}%, R: {triplet_metrics['Recall']:.2f}%) [{triplet_metrics['Correct']}/{triplet_metrics['Gold']}]")
    print(f"  • Aspect Entity F1        : {aspect_metrics['F1']:.2f}% (P: {aspect_metrics['Precision']:.2f}%, R: {aspect_metrics['Recall']:.2f}%)")
    print(f"  • Opinion Expression F1   : {opinion_metrics['F1']:.2f}% (P: {opinion_metrics['Precision']:.2f}%, R: {opinion_metrics['Recall']:.2f}%)")
    print(f"  • Macro Polarity F1       : {macro_polarity_f1:.2f}%")
    print(f"  • Empty [] Rejection      : {empty_metrics['Empty_Rejection_Accuracy']:.2f}% ({empty_metrics['Empty_Correct']}/{empty_metrics['Empty_Gold']} empty correct | hallucinated={empty_metrics['Empty_Hallucinated']} | Empty F1={empty_metrics['Empty_Rejection_F1']:.2f}%)")
    for pol_name in ["NEG", "POS", "NEU"]:
        ps = pol_results[pol_name]
        print(f"    - [{pol_name}] F1: {ps['F1']:.2f}% (P: {ps['Precision']:.2f}%, R: {ps['Recall']:.2f}%, Gold: {ps['Gold']}, Pred: {ps['Predicted']})")
    print(f"\nReport đã lưu tại: {report_file}")
    print("=" * 68 + "\n")

    return report


def main():
    parser = argparse.ArgumentParser(description="Evaluate XLM-RoBERTa Base on SemEval v2 Test Set")
    parser.add_argument("--checkpoint_dir", type=str, default=os.path.join(SEMEVAL_DIR, "finetune", "checkpoints", "best_model"))
    parser.add_argument("--test_file", type=str, default=DEFAULT_ASTE_V3_TEST_FILE)
    parser.add_argument("--max_len", type=int, default=256)
    parser.add_argument("--version", type=str, default=None)
    parser.add_argument("--output_report", type=str, default=None)
    parser.add_argument("--device", type=str, default="cuda")
    args = parser.parse_args()

    evaluate(
        checkpoint_dir=args.checkpoint_dir,
        test_file=args.test_file,
        device_str=args.device,
        max_len=args.max_len,
        version=args.version,
        output_report=args.output_report,
    )


if __name__ == "__main__":
    main()
