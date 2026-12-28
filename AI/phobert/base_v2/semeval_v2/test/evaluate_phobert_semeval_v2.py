#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI/phobert/base_v2/test/evaluate_phobert_semeval_v2.py
--------------------------------------------------------------------------------
Comprehensive Evaluation Script for PhoBERT Base v2 on SemEval v2 Test Split.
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
from train_phobert_semeval_v2 import (
    PhoBertForSemEvalASTE,
    SemEvalASTEDataset,
    semeval_collate_fn,
    ID2TAG,
    POLARITY2ID,
    ID2POLARITY
)


def compute_span_metrics(gold_spans: List[Set[Tuple[int, ...]]], pred_spans: List[Set[Tuple[int, ...]]]) -> Dict[str, float]:
    total_gold = sum(len(g) for g in gold_spans)
    total_pred = sum(len(p) for p in pred_spans)
    total_correct = sum(len(g.intersection(p)) for g, p in zip(gold_spans, pred_spans))

    p = (total_correct / total_pred * 100) if total_pred > 0 else 0.0
    r = (total_correct / total_gold * 100) if total_gold > 0 else 0.0
    f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0

    return {
        "Precision": round(p, 2),
        "Recall": round(r, 2),
        "F1": round(f1, 2),
        "Gold": total_gold,
        "Predicted": total_pred,
        "Correct": total_correct
    }


def evaluate_test_set(
    model: PhoBertForSemEvalASTE,
    data_loader: DataLoader,
    device: torch.device,
    return_predictions: bool = False,
):
    model.eval()
    all_gold_list = []
    all_pred_list = []

    with torch.no_grad():
        for batch in data_loader:
            in_ids = batch["input_ids"].to(device, non_blocking=True)
            att_m = batch["attention_mask"].to(device, non_blocking=True)
            raw_batch = batch["raw_batch"]

            outputs = model(input_ids=in_ids, attention_mask=att_m)
            bio_logits = outputs["bio_logits"]
            pred_tags_batch = torch.argmax(bio_logits, dim=-1).cpu().tolist()

            encoder_out = outputs["sequence_output"]
            cls_out = encoder_out[:, 0, :]

            for b_idx, sample in enumerate(raw_batch):
                seq_len = sample["seq_len"]
                predicted_tags = [ID2TAG[t] for t in pred_tags_batch[b_idx][:seq_len]]
                pred_triplets = model.predict_semeval_triplets(
                    sequence_output=encoder_out[b_idx],
                    cls_output=cls_out[b_idx],
                    predicted_tags=predicted_tags,
                    bpe2word=sample["bpe2word"]
                )

                gold_triplets = [
                    (tuple(sorted(t[0])), tuple(sorted(t[1])), t[2].upper())
                    for t in sample.get("semeval_triplets", [])
                ]

                all_gold_list.append(gold_triplets)
                all_pred_list.append(pred_triplets)

    metrics = compute_semeval_v2_metrics(all_gold_list, all_pred_list)
    if return_predictions:
        return metrics, all_gold_list, all_pred_list
    return metrics


def main():
    parser = argparse.ArgumentParser(description="Evaluate PhoBERT SemEval v2 Model")
    parser.add_argument("--checkpoint_dir", type=str,
                        default=os.path.join(SEMEVAL_DIR, "finetune", "checkpoints", "best_model"),
                        help="Path to checkpoint directory containing phobert_aste_weights.pt")
    parser.add_argument("--test_file", type=str,
                        default=DEFAULT_ASTE_V3_TEST_FILE,
                        help="Path to test_triplets.txt or test.json in SemEval v2 format")
    parser.add_argument("--model_name", type=str, default="vinai/phobert-base-v2")
    parser.add_argument("--batch_size", type=int, default=16)
    parser.add_argument("--max_len", type=int, default=256)
    parser.add_argument("--device", type=str, default="cuda" if torch.cuda.is_available() else "cpu")
    parser.add_argument("--output_report", type=str, default=None)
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

    device = torch.device(args.device if (torch.cuda.is_available() and "cuda" in args.device) else "cpu")
    weights_path = os.path.join(args.checkpoint_dir, "phobert_aste_weights.pt")
    if not os.path.exists(weights_path):
        raise FileNotFoundError(f"Weights file not found: {weights_path}")

    print(f"Loading checkpoint from: {weights_path} on {device}...")
    tokenizer = AutoTokenizer.from_pretrained(args.checkpoint_dir if os.path.exists(os.path.join(args.checkpoint_dir, "vocab.txt")) else args.model_name)
    pad_id = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else 1

    test_file = resolve_test_file(args.test_file)
    test_ds = SemEvalASTEDataset(test_file, tokenizer, max_len=args.max_len)
    test_loader = DataLoader(
        test_ds,
        batch_size=args.batch_size,
        shuffle=False,
        collate_fn=partial(semeval_collate_fn, pad_token_id=pad_id),
    )

    model = PhoBertForSemEvalASTE(model_name=args.model_name, dropout_rate=0.15).to(device)
    state_dict = torch.load(weights_path, map_location=device, weights_only=False)
    model.load_state_dict(state_dict)

    print(f"Evaluating PhoBERT on {len(test_ds)} SemEval v2 test samples...")
    metrics, all_gold_list, all_pred_list = evaluate_test_set(
        model, test_loader, device, return_predictions=True
    )

    # Save benchmark report
    out_file = args.output_report
    if not out_file:
        out_file = os.path.join(SCRIPT_DIR, "benchmark_reports", "phobert_base_v2_semeval_v2_report.json")

    meta = read_training_meta(args.checkpoint_dir)
    seed_val = meta.get("random_seed")
    train_time_sec = meta.get("train_time_sec")

    pred_jsonl_path = resolve_predictions_jsonl_path(args.save_predictions, out_file)
    if pred_jsonl_path:
        extra_rows = [
            {"model_name": args.model_name, **({"seed": seed_val} if seed_val is not None else {})}
            for _ in test_ds.samples
        ]
        save_predictions_jsonl(pred_jsonl_path, test_ds.samples, all_gold_list, all_pred_list, extra_rows)
        metrics["predictions_file"] = pred_jsonl_path

    semeval_txt_path = resolve_semeval_txt_path(args.save_semeval_txt, out_file)
    if semeval_txt_path:
        save_semeval_v2_predictions_txt(semeval_txt_path, test_ds.samples, all_pred_list)
        metrics["semeval_predictions_file"] = semeval_txt_path

    metrics["model_name"] = args.model_name
    metrics["format"] = "semeval_v2"
    metrics["test_file"] = test_file
    metrics["max_len"] = args.max_len
    if seed_val is not None:
        metrics["seed"] = seed_val
        metrics["random_seed"] = seed_val
    if train_time_sec is not None:
        metrics["train_time"] = train_time_sec
        metrics["train_time_sec"] = train_time_sec
    if meta.get("total_tune_and_train_time_sec") is not None:
        metrics["total_tune_and_train_time_sec"] = meta["total_tune_and_train_time_sec"]

    if not args.no_report:
        os.makedirs(os.path.dirname(os.path.abspath(out_file)), exist_ok=True)
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(metrics, f, indent=2, ensure_ascii=False)

    em = metrics["Empty_Samples"]
    rel = metrics["Triplet_Relaxed_Overlap"]
    iou = metrics["Triplet_IoU_50"]
    om50 = metrics["Opinion_Span_IoU_50"]
    print("\n" + "=" * 68)
    print("🏆 BÁO CÁO ĐÁNH GIÁ PHOBERT-BASE-V2 TRÊN SEMEVAL V2 TEST SPLIT")
    print("=" * 68)
    print(f"  • Triplet Strict Match F1 : {metrics['Triplet_Strict_Match']['F1']:.2f}% "
          f"(P: {metrics['Triplet_Strict_Match']['Precision']}%, R: {metrics['Triplet_Strict_Match']['Recall']}%) "
          f"[{metrics['Triplet_Strict_Match']['Correct']}/{metrics['Triplet_Strict_Match']['Gold']}]")
    print(f"  • Triplet Relaxed F1      : {rel['F1']:.2f}% (P: {rel['Precision']}%, R: {rel['Recall']}%) [{rel['Correct']}/{rel['Gold']}]")
    print(f"  • Triplet IoU >= 0.50 F1  : {iou['F1']:.2f}% (P: {iou['Precision']}%, R: {iou['Recall']}%) [{iou['Correct']}/{iou['Gold']}]")
    print(f"  • Aspect Entity F1        : {metrics['Aspect_Span']['F1']:.2f}% "
          f"(P: {metrics['Aspect_Span']['Precision']}%, R: {metrics['Aspect_Span']['Recall']}%)")
    print(f"  • Opinion Strict F1       : {metrics['Opinion_Span']['F1']:.2f}% "
          f"(P: {metrics['Opinion_Span']['Precision']}%, R: {metrics['Opinion_Span']['Recall']}%)")
    print(f"  • Opinion IoU >= 0.50 F1  : {om50['F1']:.2f}% (P: {om50['Precision']}%, R: {om50['Recall']}%)")
    print(f"  • Macro Polarity F1       : {metrics['Macro_Polarity_F1']:.2f}%")
    print(f"  • Empty [] Rejection      : {em['Empty_Rejection_Accuracy']:.2f}% "
          f"({em['Empty_Correct']}/{em['Empty_Gold']} | halluc={em['Empty_Hallucinated']} | F1={em['Empty_Rejection_F1']:.2f}%)")
    for pol in ["NEG", "POS", "NEU"]:
        p = metrics["Polarity_Per_Class"][pol]
        print(f"    - [{pol}] F1: {p['F1']:.2f}% (P: {p['Precision']}%, R: {p['Recall']}%, Gold: {p['Gold']}, Pred: {p['Predicted']})")
    if pred_jsonl_path:
        print(f"\nPredictions JSONL : {pred_jsonl_path}")
    if semeval_txt_path:
        print(f"SemEval-V2 txt    : {semeval_txt_path}")
    if not args.no_report:
        print(f"Report đã lưu tại: {out_file}")
    print("=" * 68)


if __name__ == "__main__":
    main()
