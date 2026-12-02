#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Shared utilities for loading, parsing, and evaluating SemEval ASTE-Data-V2
(`aste_v3_format`) datasets across both Extractive and Seq2Seq models.
"""

import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple


VALID_POLARITIES = {"POS", "NEG", "NEU"}


def get_project_root(start_file: str = __file__) -> str:
    """Walk upward from start_file to locate the RadiNet repository root."""
    curr = os.path.abspath(start_file)
    while curr != os.path.dirname(curr):
        if os.path.exists(os.path.join(curr, ".git")) or (
            os.path.exists(os.path.join(curr, "data")) and os.path.exists(os.path.join(curr, "AI"))
        ):
            return curr
        curr = os.path.dirname(curr)
    return "/home/counting/Workspaces/ryan/RadiNet"


PROJECT_ROOT = get_project_root(__file__)
DEFAULT_ASTE_V3_DIR = os.path.join(PROJECT_ROOT, "data", "processed", "aste_v3_format")
DEFAULT_ASTE_V3_TEST_FILE = os.path.join(DEFAULT_ASTE_V3_DIR, "test_triplets.txt")


def _first_existing_file(directory: str, candidates: Tuple[str, ...], split_label: str) -> str:
    for name in candidates:
        path = os.path.join(directory, name)
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(
        f"Missing {split_label} file in '{directory}'. Tried: {', '.join(candidates)}"
    )


def resolve_split_files(data_dir: str) -> Tuple[str, str, str]:
    """Resolve (train, dev, test) paths supporting aste_v3_format (.txt) and legacy semeval_v2 (.json)."""
    train_path = _first_existing_file(
        data_dir, ("train_triplets.txt", "train.txt", "train.json"), "train"
    )
    dev_path = _first_existing_file(
        data_dir, ("dev_triplets.txt", "dev.txt", "val.txt", "dev.json", "val.json"), "dev/val"
    )
    test_path = _first_existing_file(
        data_dir, ("test_triplets.txt", "test.txt", "test.json"), "test"
    )
    return train_path, dev_path, test_path


def resolve_test_file(path_or_dir: str) -> str:
    """Resolve a test file path directly or from a dataset directory."""
    if os.path.isdir(path_or_dir):
        return _first_existing_file(
            path_or_dir, ("test_triplets.txt", "test.txt", "test.json"), "test"
        )
    if os.path.isfile(path_or_dir):
        return path_or_dir
    raise FileNotFoundError(f"Missing test file: {path_or_dir}")


def _normalize_triplets(
    raw_triplets: Iterable[Any], num_tokens: int = -1
) -> List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]:
    """Normalize triplets into sorted index tuples and validate token bounds if num_tokens > 0."""
    seen: Set[Tuple[Tuple[int, ...], Tuple[int, ...], str]] = set()
    normalized: List[Tuple[Tuple[int, ...], Tuple[int, ...], str]] = []
    for item in raw_triplets:
        if not isinstance(item, (tuple, list)) or len(item) != 3:
            continue
        a_raw, o_raw, pol_raw = item
        if not isinstance(a_raw, (list, tuple)) or not isinstance(o_raw, (list, tuple)):
            continue
        try:
            a_idx = tuple(sorted(int(x) for x in a_raw))
            o_idx = tuple(sorted(int(x) for x in o_raw))
        except (TypeError, ValueError):
            continue
        if not a_idx or not o_idx:
            continue
        if num_tokens > 0 and (max(a_idx) >= num_tokens or max(o_idx) >= num_tokens or min(a_idx) < 0 or min(o_idx) < 0):
            continue
        pol = str(pol_raw).strip().upper()
        if pol not in VALID_POLARITIES:
            pol = "NEG"
        key = (a_idx, o_idx, pol)
        if key not in seen:
            seen.add(key)
            normalized.append(key)
    return normalized


def format_semeval_v2_seq2seq_target(
    triplets: Iterable[Tuple[Tuple[int, ...], Tuple[int, ...], str]]
) -> str:
    """Linearize SemEval V2 index triplets into `( 0 1 | 4 | POS ) ; ...` or `None`.

    Space-separating all delimiters prevents `<unk>` corruption of adjacent brackets
    like `9]` in PhoBERT/BARTpho-word vocabularies while preserving exact token indices.
    """
    formatted = []
    for a_idx, o_idx, pol in triplets:
        if not a_idx or not o_idx:
            continue
        a_str = " ".join(str(i) for i in sorted(a_idx))
        o_str = " ".join(str(i) for i in sorted(o_idx))
        formatted.append(f"( {a_str} | {o_str} | {str(pol).strip().upper()} )")
    return " ; ".join(formatted) if formatted else "None"


def parse_semeval_v2_string(text: str) -> List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]:
    """Parse linearized SemEval V2 output (`[([a], [o], 'POL')]` or `( a | o | POL )`)."""
    if not text or text.strip().lower() in {"[]", "none", ""}:
        return []
    text_clean = text.strip()
    if text_clean.startswith("["):
        try:
            val = ast.literal_eval(text_clean)
            if isinstance(val, list):
                return _normalize_triplets(val)
        except Exception:
            pass

    triplets = []
    # Format 1: [([0, 1], [4], 'POS')] (or truncated)
    bracket_pat = re.compile(
        r"\(\s*\[([0-9,\s]*)\]\s*,\s*\[([0-9,\s]*)\]\s*,\s*['\"](POS|NEG|NEU)['\"]\s*\)"
    )
    for m in bracket_pat.finditer(text_clean):
        a_idx = [int(x.strip()) for x in m.group(1).split(",") if x.strip().isdigit()]
        o_idx = [int(x.strip()) for x in m.group(2).split(",") if x.strip().isdigit()]
        if a_idx and o_idx:
            triplets.append((a_idx, o_idx, m.group(3).upper()))

    # Format 2: ( 0 1 | 4 | POS ) ; ...
    if not triplets:
        pipe_pat = re.compile(
            r"\(\s*([0-9\s]+)\s*\|\s*([0-9\s]+)\s*\|\s*(POS|NEG|NEU)\s*\)"
        )
        for m in pipe_pat.finditer(text_clean):
            a_idx = [int(x) for x in m.group(1).split() if x.isdigit()]
            o_idx = [int(x) for x in m.group(2).split() if x.isdigit()]
            if a_idx and o_idx:
                triplets.append((a_idx, o_idx, m.group(3).upper()))

    return _normalize_triplets(triplets)


def load_semeval_v2_items(data_path: str) -> List[Dict[str, Any]]:
    """Load SemEval V2 `.txt` (`sentence####triplets`) or `.json` records uniformly."""
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Missing dataset at: {data_path}")

    items: List[Dict[str, Any]] = []
    if data_path.endswith(".json"):
        with open(data_path, "r", encoding="utf-8") as f:
            raw_items = json.load(f)
        for idx, item in enumerate(raw_items):
            tokens = item.get("tokens") or item.get("sentence", "").split()
            if not tokens:
                continue
            sent = item.get("sentence") or " ".join(tokens)
            triplets = _normalize_triplets(item.get("semeval_triplets", []), len(tokens))
            target_text = item.get("target_text") or str([(list(a), list(o), p) for a, o, p in triplets])
            items.append({
                "id": item.get("id", f"sample_{idx}"),
                "tokens": tokens,
                "sentence": sent,
                "semeval_triplets": triplets,
                "target_text": target_text,
            })
        return items

    with open(data_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            parts = line.split("####", 1)
            sent = parts[0].strip()
            tokens = sent.split()
            if not tokens:
                continue
            tgt = parts[1].strip() if len(parts) > 1 else "[]"
            triplets = parse_semeval_v2_string(tgt)
            triplets = _normalize_triplets(triplets, len(tokens))
            items.append({
                "id": f"sample_{idx}",
                "tokens": tokens,
                "sentence": sent,
                "semeval_triplets": triplets,
                "target_text": tgt,
            })
    return items


def _prf(correct: int, pred: int, gold: int) -> Tuple[float, float, float]:
    prec = (correct / pred * 100.0) if pred > 0 else 0.0
    rec = (correct / gold * 100.0) if gold > 0 else 0.0
    f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    return round(prec, 2), round(rec, 2), round(f1, 2)


def compute_empty_sample_metrics(
    all_gold: List[Iterable[Any]],
    all_pred: List[Iterable[Any]],
) -> Dict[str, Any]:
    """Measure how accurately the model preserves empty `[]` (rejected / non-flood) samples."""
    empty_gold = 0
    empty_correct = 0
    empty_hallucinated = 0
    non_empty_gold = 0
    non_empty_predicted_empty = 0

    for golds, preds in zip(all_gold, all_pred):
        g_empty = len(list(golds)) == 0
        p_empty = len(list(preds)) == 0
        if g_empty:
            empty_gold += 1
            if p_empty:
                empty_correct += 1
            else:
                empty_hallucinated += 1
        else:
            non_empty_gold += 1
            if p_empty:
                non_empty_predicted_empty += 1

    pred_empty_total = empty_correct + non_empty_predicted_empty
    prec = (empty_correct / pred_empty_total * 100.0) if pred_empty_total > 0 else 0.0
    rec = (empty_correct / empty_gold * 100.0) if empty_gold > 0 else 0.0
    f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    return {
        "Empty_Gold": empty_gold,
        "Empty_Correct": empty_correct,
        "Empty_Hallucinated": empty_hallucinated,
        "Empty_Rejection_Accuracy": round(rec, 2),
        "Empty_Rejection_Precision": round(prec, 2),
        "Empty_Rejection_F1": round(f1, 2),
        "NonEmpty_Gold": non_empty_gold,
        "NonEmpty_Predicted_Empty": non_empty_predicted_empty,
    }


def compute_semeval_v2_metrics(
    all_gold: List[List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]],
    all_pred: List[List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]],
) -> Dict[str, Any]:
    """Compute Strict Triplet Match, Aspect Span, Opinion Span, and Per-Class Polarity metrics."""
    n_gold_t = n_pred_t = n_corr_t = 0
    n_gold_a = n_pred_a = n_corr_a = 0
    n_gold_o = n_pred_o = n_corr_o = 0

    pol_counts = {
        pol: {"gold": 0, "pred": 0, "correct": 0} for pol in ("NEG", "POS", "NEU")
    }

    for golds, preds in zip(all_gold, all_pred):
        g_t = {(tuple(a), tuple(o), str(p).upper()) for a, o, p in golds}
        p_t = {(tuple(a), tuple(o), str(p).upper()) for a, o, p in preds}
        corr_t = g_t & p_t

        n_gold_t += len(g_t)
        n_pred_t += len(p_t)
        n_corr_t += len(corr_t)

        g_a = {a for a, _, _ in g_t}
        p_a = {a for a, _, _ in p_t}
        n_gold_a += len(g_a)
        n_pred_a += len(p_a)
        n_corr_a += len(g_a & p_a)

        g_o = {o for _, o, _ in g_t}
        p_o = {o for _, o, _ in p_t}
        n_gold_o += len(g_o)
        n_pred_o += len(p_o)
        n_corr_o += len(g_o & p_o)

        for pol in ("NEG", "POS", "NEU"):
            g_pol = {(a, o) for a, o, p in g_t if p == pol}
            p_pol = {(a, o) for a, o, p in p_t if p == pol}
            pol_counts[pol]["gold"] += len(g_pol)
            pol_counts[pol]["pred"] += len(p_pol)
            pol_counts[pol]["correct"] += len(g_pol & p_pol)

    t_p, t_r, t_f1 = _prf(n_corr_t, n_pred_t, n_gold_t)
    a_p, a_r, a_f1 = _prf(n_corr_a, n_pred_a, n_gold_a)
    o_p, o_r, o_f1 = _prf(n_corr_o, n_pred_o, n_gold_o)

    polarity_results: Dict[str, Any] = {}
    macro_sum = 0.0
    for pol in ("NEG", "POS", "NEU"):
        c = pol_counts[pol]
        pp, pr, pf = _prf(c["correct"], c["pred"], c["gold"])
        polarity_results[pol] = {
            "Precision": pp,
            "Recall": pr,
            "F1": pf,
            "Gold": c["gold"],
            "Predicted": c["pred"],
            "Correct": c["correct"],
        }
        macro_sum += pf

    return {
        "Triplet_Strict_Match": {
            "Precision": t_p,
            "Recall": t_r,
            "F1": t_f1,
            "Gold": n_gold_t,
            "Predicted": n_pred_t,
            "Correct": n_corr_t,
        },
        "Aspect_Span": {
            "Precision": a_p,
            "Recall": a_r,
            "F1": a_f1,
            "Gold": n_gold_a,
            "Predicted": n_pred_a,
            "Correct": n_corr_a,
        },
        "Opinion_Span": {
            "Precision": o_p,
            "Recall": o_r,
            "F1": o_f1,
            "Gold": n_gold_o,
            "Predicted": n_pred_o,
            "Correct": n_corr_o,
        },
        "Macro_Polarity_F1": round(macro_sum / 3.0, 2),
        "Polarity_Per_Class": polarity_results,
        "Empty_Samples": compute_empty_sample_metrics(all_gold, all_pred),
    }


def file_md5(filepath: str) -> str:
    """Return hex MD5 of a file, or 'missing' if absent."""
    if not filepath or not os.path.isfile(filepath):
        return "missing"
    md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            md5.update(chunk)
    return md5.hexdigest()


def get_git_commit_sha() -> str:
    """Return the current git HEAD commit SHA if available."""
    try:
        return (
            subprocess.check_output(
                ["git", "rev-parse", "HEAD"],
                cwd=PROJECT_ROOT,
                stderr=subprocess.DEVNULL,
            )
            .decode()
            .strip()
        )
    except Exception:
        return "unknown"


def archive_versioned_checkpoint(
    checkpoints_dir: str,
    version: str,
    model_name: str,
    weight_filename: str,
    dataset_files: Dict[str, str],
    best_params: Optional[Dict[str, Any]] = None,
    training_summary: Optional[Dict[str, Any]] = None,
    test_report_path: Optional[str] = None,
    extra: Optional[Dict[str, Any]] = None,
) -> str:
    """Snapshot `best_model/`, Optuna study, test report, and metadata under `versions/<version>/`."""
    version_dir = os.path.join(checkpoints_dir, "versions", version)
    version_best_dir = os.path.join(version_dir, "best_model")
    active_best_dir = os.path.join(checkpoints_dir, "best_model")
    os.makedirs(version_best_dir, exist_ok=True)

    # Copy all files inside best_model/ (weights, tokenizer, training_history.json)
    if os.path.isdir(active_best_dir):
        for fname in os.listdir(active_best_dir):
            src = os.path.join(active_best_dir, fname)
            if os.path.isfile(src) and fname != "version_meta.json":
                shutil.copy2(src, os.path.join(version_best_dir, fname))

    # Copy Optuna study and test benchmark report if present
    optuna_src = os.path.join(checkpoints_dir, "optuna_study.json")
    if os.path.isfile(optuna_src):
        shutil.copy2(optuna_src, os.path.join(version_dir, "optuna_study.json"))

    test_summary = None
    if test_report_path and os.path.isfile(test_report_path):
        shutil.copy2(test_report_path, os.path.join(version_dir, "test_report.json"))
        with open(test_report_path, "r", encoding="utf-8") as f:
            test_summary = json.load(f)

    meta = {
        "version": version,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "model_name": model_name,
        "weight_filename": weight_filename,
        "weight_md5": file_md5(os.path.join(version_best_dir, weight_filename)),
        "git_commit_sha": get_git_commit_sha(),
        "datasets": {
            split: {"path": p, "md5": file_md5(p)} for split, p in dataset_files.items()
        },
        "best_params": best_params or {},
        "training_summary": training_summary or {},
        "test_summary": test_summary,
    }
    if extra:
        meta.update(extra)

    with open(os.path.join(version_dir, "version_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    if os.path.isdir(active_best_dir):
        with open(os.path.join(active_best_dir, "version_meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2, ensure_ascii=False)

    return version_dir
