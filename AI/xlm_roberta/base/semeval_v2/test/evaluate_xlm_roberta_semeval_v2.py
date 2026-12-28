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
from functools import partial
from typing import List, Dict, Tuple, Set, Optional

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

from AI.adapters.semeval_v2_loader import (
    DEFAULT_ASTE_V3_TEST_FILE,
    compute_semeval_v2_metrics,
    read_training_meta,
    resolve_predictions_jsonl_path,
    resolve_semeval_txt_path,
    resolve_test_file,
    save_predictions_jsonl,
    save_semeval_v2_predictions_txt,
)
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
    save_predictions: Optional[str] = None,
    save_semeval_txt: Optional[str] = None,
    no_report: bool = False,
):
    device = torch.device(device_str if torch.cuda.is_available() and "cuda" in device_str else "cpu")
    weights_path = os.path.join(checkpoint_dir, "xlm_roberta_aste_weights.pt")

    if not os.path.exists(weights_path):
        raise FileNotFoundError(f"Missing weights checkpoint at: {weights_path}")

    print(f"Loading checkpoint from: {weights_path} on {device}...")
    tokenizer = AutoTokenizer.from_pretrained(checkpoint_dir)
    pad_id = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else 1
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
        num_workers=2 if device.type == "cuda" else 0,
        pin_memory=(device.type == "cuda"),
        collate_fn=partial(semeval_collate_fn, pad_token_id=pad_id),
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
    relaxed_metrics = report["Triplet_Relaxed_Overlap"]
    iou50_metrics = report["Triplet_IoU_50"]
    aspect_metrics = report["Aspect_Span"]
    opinion_metrics = report["Opinion_Span"]
    macro_polarity_f1 = report["Macro_Polarity_F1"]
    pol_results = report["Polarity_Per_Class"]
    empty_metrics = report["Empty_Samples"]

    report_dir = os.path.join(TEST_DIR, "benchmark_reports")
    os.makedirs(report_dir, exist_ok=True)
    if version:
        report["checkpoint_version"] = version

    meta = read_training_meta(checkpoint_dir)
    seed_val = meta.get("random_seed")
    train_time_sec = meta.get("train_time_sec")
    if seed_val is not None:
        report["seed"] = seed_val
        report["random_seed"] = seed_val
    if train_time_sec is not None:
        report["train_time"] = train_time_sec
        report["train_time_sec"] = train_time_sec
    if meta.get("total_tune_and_train_time_sec") is not None:
        report["total_tune_and_train_time_sec"] = meta["total_tune_and_train_time_sec"]
    report["model_name"] = "xlm-roberta-base"
    report["format"] = "semeval_v2"
    report["test_file"] = test_file
    report["max_len"] = max_len

    report_file = output_report or os.path.join(report_dir, "xlm_roberta_base_semeval_v2_report.json")
    pred_jsonl_path = resolve_predictions_jsonl_path(save_predictions, report_file)
    if pred_jsonl_path:
        extra_rows = [
            {"model_name": "xlm-roberta-base", **({"seed": seed_val} if seed_val is not None else {})}
            for _ in test_ds.samples
        ]
        save_predictions_jsonl(pred_jsonl_path, test_ds.samples, all_gold_list, all_pred_list, extra_rows)
        report["predictions_file"] = pred_jsonl_path

    semeval_txt_path = resolve_semeval_txt_path(save_semeval_txt, report_file)
    if semeval_txt_path:
        save_semeval_v2_predictions_txt(semeval_txt_path, test_ds.samples, all_pred_list)
        report["semeval_predictions_file"] = semeval_txt_path

    if not no_report:
        os.makedirs(os.path.dirname(os.path.abspath(report_file)), exist_ok=True)
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        if version and not output_report:
            ver_report = os.path.join(report_dir, f"xlm_roberta_base_semeval_v2_report_{version}.json")
            with open(ver_report, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2, ensure_ascii=False)

    opinion_iou50 = report["Opinion_Span_IoU_50"]
    print("\n" + "=" * 68)
    print("🏆 BÁO CÁO ĐÁNH GIÁ XLM-ROBERTA BASE TRÊN SEMEVAL V2 TEST SPLIT")
    print("=" * 68)
    print(f"  • Triplet Strict Match F1 : {triplet_metrics['F1']:.2f}% (P: {triplet_metrics['Precision']:.2f}%, R: {triplet_metrics['Recall']:.2f}%) [{triplet_metrics['Correct']}/{triplet_metrics['Gold']}]")
    print(f"  • Triplet Relaxed F1      : {relaxed_metrics['F1']:.2f}% (P: {relaxed_metrics['Precision']:.2f}%, R: {relaxed_metrics['Recall']:.2f}%) [{relaxed_metrics['Correct']}/{relaxed_metrics['Gold']}]")
    print(f"  • Triplet IoU >= 0.50 F1  : {iou50_metrics['F1']:.2f}% (P: {iou50_metrics['Precision']:.2f}%, R: {iou50_metrics['Recall']:.2f}%) [{iou50_metrics['Correct']}/{iou50_metrics['Gold']}]")
    print(f"  • Aspect Entity F1        : {aspect_metrics['F1']:.2f}% (P: {aspect_metrics['Precision']:.2f}%, R: {aspect_metrics['Recall']:.2f}%)")
    print(f"  • Opinion Strict F1       : {opinion_metrics['F1']:.2f}% (P: {opinion_metrics['Precision']:.2f}%, R: {opinion_metrics['Recall']:.2f}%)")
    print(f"  • Opinion IoU >= 0.50 F1  : {opinion_iou50['F1']:.2f}% (P: {opinion_iou50['Precision']:.2f}%, R: {opinion_iou50['Recall']:.2f}%)")
    print(f"  • Macro Polarity F1       : {macro_polarity_f1:.2f}%")
    print(f"  • Empty [] Rejection      : {empty_metrics['Empty_Rejection_Accuracy']:.2f}% ({empty_metrics['Empty_Correct']}/{empty_metrics['Empty_Gold']} empty correct | hallucinated={empty_metrics['Empty_Hallucinated']} | Empty F1={empty_metrics['Empty_Rejection_F1']:.2f}%)")
    for pol_name in ["NEG", "POS", "NEU"]:
        ps = pol_results[pol_name]
        print(f"    - [{pol_name}] F1: {ps['F1']:.2f}% (P: {ps['Precision']:.2f}%, R: {ps['Recall']:.2f}%, Gold: {ps['Gold']}, Pred: {ps['Predicted']})")
    if pred_jsonl_path:
        print(f"\nPredictions JSONL : {pred_jsonl_path}")
    if semeval_txt_path:
        print(f"SemEval-V2 txt    : {semeval_txt_path}")
    if not no_report:
        print(f"Report đã lưu tại: {report_file}")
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
    parser.add_argument(
        "--save_predictions",
        nargs="?",
        const="AUTO",
        default=None,
        help="Save per-sentence predictions to JSONL (auto path from report or explicit path).",
    )
    parser.add_argument(
        "--save_semeval_txt",
        nargs="?",
        const="AUTO",
        default=None,
        help="Save per-sentence predictions in SemEval-V2 .txt format (auto path from report or explicit path).",
    )
    parser.add_argument(
        "--no_report",
        action="store_true",
        help="Skip writing the JSON report (useful when only exporting dev predictions).",
    )
    args = parser.parse_args()

    evaluate(
        checkpoint_dir=args.checkpoint_dir,
        test_file=args.test_file,
        device_str=args.device,
        max_len=args.max_len,
        version=args.version,
        output_report=args.output_report,
        save_predictions=args.save_predictions,
        save_semeval_txt=args.save_semeval_txt,
        no_report=args.no_report,
    )


if __name__ == "__main__":
    main()
