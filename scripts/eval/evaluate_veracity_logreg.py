#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/eval/evaluate_veracity_logreg.py
--------------------------------------------------------------------------------
Task T-A2: Empirical Validation of Veracity Scoring Weights via 5-Fold Stratified
Cross-Validation Logistic Regression vs. Handcrafted Weights (0.40 / 0.35 / 0.25).

Methodology (Zero-Leakage & Reproducible):
1. Loads ground-truth labeled flood/non-flood reports from data/audit/veracity_eval_200.jsonl
   (N = 200: 100 real TP.HCM flood incidents vs. 100 authentic negative/noise/outside/non-incident posts).
2. Builds a strictly chronological background stream from data/raw/episodes/ (street-level
   georeferenced events) so Spatio-Temporal Consensus (500m / 60 min) in VeracityChecker
   reflects realistic multi-source corroboration with ZERO future leakage.
3. Extracts the exact 3 production veracity features directly via pipeline/veracity_checker.py:
     - content_score    (Tier 1: content/media heuristic fallback when :8001 offline)
     - weather_score    (Tier 2: live Open-Meteo Archive API hourly rainfall at post time & GPS)
     - consensus_score  (Tier 3: 500m / 60-min spatio-temporal corroboration)
   Also logs Open-Meteo Archive precipitation_mm and disk-caches weather calls for instant reruns.
4. Evaluates & compares strictly on out-of-fold (OOF) predictions across 5 Stratified folds (seed=42):
     (A) Handcrafted Formula (0.40*content + 0.35*weather + 0.25*consensus)
         - Production Confirmed threshold (>= 0.75)
         - Production Suspect threshold (>= 0.65)
         - CV-tuned threshold (tuned on train folds only, evaluated OOF)
     (B) L2-Regularized Logistic Regression (pure NumPy exact Newton-Raphson / IRLS,
         zero external sklearn dependency, per-fold StandardScaler fit on train only)
         - Primary 3-feature model: [content_score, weather_score, consensus_score]
         - Diagnostic ablation (+ upstream event_processor text-guard & HCMC-geo indicator)
5. Reports Precision, Recall, F1, Accuracy (with 95% Wilson CI), ROC-AUC, PR-AUC, Brier Score,
   learned fold-averaged normalized weights (w_content, w_weather, w_consensus), subtype error
   breakdown, and Paired Bootstrap two-sided p-value (10,000 resamples, Koehn 2004).
"""

import argparse
import email.utils
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Configure local OSM road index & fast offline AI microservice fallback before importing VeracityChecker
OSM_INDEX_DEFAULT = PROJECT_ROOT / "data" / "osm_named_roads.sqlite3"
if OSM_INDEX_DEFAULT.is_file():
    os.environ["RADINET_OSM_ROAD_INDEX"] = str(OSM_INDEX_DEFAULT)
os.environ["RADINET_NOMINATIM_SEARCH_URL"] = ""

import pipeline.veracity_checker as vc_mod
from core.gazetteer import match_hotspot
from pipeline.event_processor import clean_stream_text, analyze_severity_heuristic

Z_95 = 1.959963984540054


def wilson_ci(successes: int, total: int, z: float = Z_95) -> Dict[str, Any]:
    if total <= 0:
        return {"n": 0, "correct": 0, "pct": 0.0, "ci95_low_pct": 0.0, "ci95_high_pct": 0.0}
    p = successes / total
    denom = 1.0 + (z * z) / total
    center = (p + (z * z) / (2.0 * total)) / denom
    half = (z / denom) * math.sqrt((p * (1.0 - p)) / total + (z * z) / (4.0 * total * total))
    return {
        "n": int(total),
        "correct": int(successes),
        "pct": round(p * 100.0, 2),
        "ci95_low_pct": round(max(0.0, center - half) * 100.0, 2),
        "ci95_high_pct": round(min(1.0, center + half) * 100.0, 2),
    }


def parse_timestamp(rec: Dict[str, Any]) -> Optional[int]:
    for k in ("createTime", "timestamp", "create_time"):
        v = rec.get(k)
        if isinstance(v, (int, float)) and v > 1_000_000_000:
            return int(v)
    for k in ("createTimeISO", "time", "extracted_iso"):
        v = rec.get(k)
        if isinstance(v, str) and len(v) >= 10:
            try:
                dt = datetime.fromisoformat(v.replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return int(dt.timestamp())
            except Exception:
                pass
    v = rec.get("published")
    if isinstance(v, str) and v.strip():
        try:
            dt = email.utils.parsedate_to_datetime(v)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return int(dt.timestamp())
        except Exception:
            pass
    ed = rec.get("extracted_date")
    if isinstance(ed, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", ed.strip()):
        dt = datetime.strptime(ed.strip(), "%Y-%m-%d").replace(hour=10, tzinfo=timezone.utc)
        return int(dt.timestamp())
    return None


class CachedVeracityChecker(vc_mod.VeracityChecker):
    """VeracityChecker subclass adding persistent JSON caching for Open-Meteo Archive calls."""

    def __init__(self, weather_cache_path: Path, **kwargs):
        super().__init__(**kwargs)
        self.weather_cache_path = weather_cache_path
        self.disk_cache: Dict[str, Any] = {}
        self.api_calls = 0
        self.cache_hits = 0
        if weather_cache_path.is_file():
            try:
                self.disk_cache = json.loads(weather_cache_path.read_text(encoding="utf-8"))
            except Exception:
                self.disk_cache = {}

    def _weather_series(self, lat, lon, local_day, historical):
        lat_r, lon_r = round(lat, 2), round(lon, 2)
        dkey = f"{lat_r:.2f}|{lon_r:.2f}|{local_day if historical else 'live'}"
        if dkey in self.disk_cache:
            self.cache_hits += 1
            entry = self.disk_cache[dkey]
            return entry["series"], entry.get("error")
        self.api_calls += 1
        series, err = super()._weather_series(lat, lon, local_day, historical)
        if series:  # Only persist successful fetches
            self.disk_cache[dkey] = {"series": series, "error": err}
        return series, err

    def save_disk_cache(self):
        self.weather_cache_path.parent.mkdir(parents=True, exist_ok=True)
        self.weather_cache_path.write_text(
            json.dumps(self.disk_cache, ensure_ascii=False), encoding="utf-8"
        )


def build_raw_event(rec: Dict[str, Any], plat: str, text_field: str, fallback_id: str, ts: int) -> Dict[str, Any]:
    txt = str(rec.get(text_field) or "").strip()
    url = rec.get("url") or rec.get("webVideoUrl") or ""
    media_urls = list(rec.get("mediaUrls") or [])
    if isinstance(rec.get("media"), list) and rec["media"]:
        media_val = rec["media"]
    else:
        media_val = None
    hotspot = match_hotspot(txt)
    loc = None
    if hotspot:
        loc = {
            "street": hotspot.get("street", ""),
            "display_name": hotspot.get("display_name", ""),
            "ward": hotspot.get("ward", ""),
            "lat": hotspot["lat"],
            "lon": hotspot["lon"],
            "precision": hotspot.get("precision", "unresolved"),
            "cause": hotspot.get("cause", "rain"),
            "type": hotspot.get("type", ""),
        }
    return {
        "id": str(rec.get("id") or rec.get("postId") or fallback_id),
        "platform": plat,
        "text": txt,
        "title": rec.get("title", ""),
        "url": url,
        "media": media_val,
        "media_urls": media_urls,
        "media_type": "video" if (rec.get("isVideo") or plat in ("tiktok", "youtube")) else "text",
        "timestamp": ts,
        "create_time": ts,
        "historical_timestamp": ts,
        "lat": loc["lat"] if loc else None,
        "lon": loc["lon"] if loc else None,
        "location": loc,
    }


def extract_features_chronological(
    eval_rows: List[Dict[str, Any]],
    episodes_root: Path,
    weather_cache_path: Path,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Replay all raw episode records in ascending chronological order to build authentic
    500m / 60-min spatio-temporal consensus without future leakage, while running
    VeracityChecker.verify_event() on each of the 200 labeled evaluation records.
    """
    # Disable HTTP timeout delay to offline :8001 microservice (exact fallback path)
    vc_mod.AI_MICROSERVICE_URL = "offline://disabled"

    # Load source files referenced by eval rows and entire episodes corpus
    source_cache: Dict[str, List[Dict[str, Any]]] = {}
    eval_key_map: Dict[Tuple[str, int], Dict[str, Any]] = {}
    eval_timestamps = []
    for row in eval_rows:
        sf = row["source_file"].replace("\\", "/")
        eval_key_map[(sf, int(row["record_index"]))] = row
        eval_timestamps.append(int(row["timestamp"]))
    eval_timestamps.sort()

    def within_consensus_window(ts_val: int, window_s: int = 3600) -> bool:
        # Exact mathematical filter: a background event > 3600s from every eval event
        # cannot contribute to 60-minute spatio-temporal consensus.
        import bisect
        pos = bisect.bisect_left(eval_timestamps, ts_val)
        if pos < len(eval_timestamps) and abs(eval_timestamps[pos] - ts_val) <= window_s:
            return True
        if pos > 0 and abs(eval_timestamps[pos - 1] - ts_val) <= window_s:
            return True
        return False

    timeline = []
    for ep in sorted(os.listdir(episodes_root)):
        ep_dir = episodes_root / ep
        if not ep_dir.is_dir():
            continue
        for plat in ("news", "facebook", "tiktok", "youtube"):
            fn = f"{plat}_raw.json"
            fp = ep_dir / fn
            if not fp.is_file():
                continue
            rel = f"data/raw/episodes/{ep}/{fn}"
            data = json.loads(fp.read_text(encoding="utf-8-sig"))
            source_cache[rel] = data
            tf = "title" if plat == "news" else "text"
            for idx, rec in enumerate(data):
                key = (rel, idx)
                eval_row = eval_key_map.get(key)
                ts = int(eval_row["timestamp"]) if eval_row else parse_timestamp(rec)
                if not ts:
                    continue
                if eval_row is None and not within_consensus_window(ts, 3600):
                    continue
                txt = str(rec.get(tf) or "").strip()
                if len(txt) < 12:
                    continue
                timeline.append((ts, 0 if eval_row is None else 1, rel, idx, plat, tf, eval_row))

    # Strict chronological sort (background records at same timestamp inserted before eval item)
    timeline.sort(key=lambda x: (x[0], x[1], x[2], x[3]))
    print(f"      Chronological timeline filtered to {len(timeline)} events (200 eval + {len(timeline) - len(eval_rows)} in-window background).", flush=True)

    checker = CachedVeracityChecker(weather_cache_path=weather_cache_path, enable_weather_check=True)
    extracted_by_id: Dict[str, Dict[str, Any]] = {}
    bg_street_indexed = 0

    for ts, _kind, rel, idx, plat, tf, eval_row in timeline:
        rec = source_cache[rel][idx]
        if eval_row is None:
            # Background record for realistic spatio-temporal consensus:
            # Mirror production pipeline: only street-level clean flood reports enter consensus memory
            txt = str(rec.get(tf) or "").strip()
            cleaned = clean_stream_text(txt)
            if not cleaned or not analyze_severity_heuristic(cleaned):
                continue
            hotspot = match_hotspot(cleaned)
            if not hotspot or hotspot.get("precision") != "street":
                continue
            bg_id = f"bg_{rel}_{idx}"
            bg_url = vc_mod.report_url(rec.get("url") or rec.get("webVideoUrl") or "")
            checker.recent_events.append({
                "id": bg_id,
                "url": bg_url,
                "lat": hotspot["lat"],
                "lon": hotspot["lon"],
                "timestamp": ts,
            })
            bg_street_indexed += 1
        else:
            event = build_raw_event(rec, plat, tf, eval_row["id"], ts)
            verified = checker.verify_event(event, reference_time=ts)
            ver = verified["veracity"]
            content_score = float(ver["content_check"]["content_score"])
            weather_eval = ver["weather_check"]
            weather_score = float(weather_eval["score"])
            ev_count = int(ver["evidence_count"])
            loc = event.get("location") or {}
            prec = loc.get("precision", "unresolved")
            if event.get("lat") and event.get("lon") and prec not in ("ward", "city"):
                consensus_score = 1.0 if ev_count >= 3 else (0.80 if ev_count == 2 else 0.50)
            else:
                consensus_score = 0.40

            # Upstream guard indicators (for diagnostic ablation only — NOT used in primary 3-feature model)
            cleaned = clean_stream_text(event["text"])
            sev = analyze_severity_heuristic(cleaned) if cleaned else None
            passes_text_guard = 1.0 if (cleaned is not None and sev is not None) else 0.0
            has_hcmc_geo = 1.0 if (loc and prec != "unresolved") else 0.0

            handcrafted_score = round(0.40 * content_score + 0.35 * weather_score + 0.25 * consensus_score, 4)

            extracted_by_id[eval_row["id"]] = {
                "id": eval_row["id"],
                "is_real_flood": int(eval_row["is_real_flood"]),
                "subtype": eval_row["subtype"],
                "platform": eval_row["platform"],
                "source_group": eval_row["source_group"],
                "episode": eval_row["episode"],
                "date_utc": eval_row["date_utc"],
                "geo_precision": prec,
                "content_score": round(content_score, 4),
                "weather_score": round(weather_score, 4),
                "consensus_score": round(consensus_score, 4),
                "evidence_count": ev_count,
                "precipitation_mm": weather_eval.get("precipitation_mm"),
                "weather_checked": bool(weather_eval.get("checked")),
                "weather_reason": weather_eval.get("reason", ""),
                "handcrafted_score": handcrafted_score,
                "handcrafted_status": ver["status"],
                "passes_text_guard": passes_text_guard,
                "has_hcmc_geo": has_hcmc_geo,
                "text_snippet": " ".join(event["text"].split())[:160],
            }
            if len(extracted_by_id) % 40 == 0:
                checker.save_disk_cache()
                print(f"      Processed {len(extracted_by_id)}/{len(eval_rows)} eval items (API calls={checker.api_calls}, cache hits={checker.cache_hits})...", flush=True)

    checker.save_disk_cache()
    ordered = [extracted_by_id[r["id"]] for r in eval_rows]
    meta = {
        "background_street_events_replayed": bg_street_indexed,
        "open_meteo_api_calls": checker.api_calls,
        "open_meteo_cache_hits": checker.cache_hits,
        "weather_checked_count": sum(1 for x in ordered if x["weather_checked"]),
    }
    return ordered, meta


# =============================================================================
# PURE NUMPY STATISTICAL & ML PRIMITIVES (EXACT L2 LOGREG, AUC, BOOTSTRAP)
# =============================================================================
def sigmoid(z: np.ndarray) -> np.ndarray:
    z = np.clip(z, -35.0, 35.0)
    return 1.0 / (1.0 + np.exp(-z))


def fit_l2_logistic_regression(
    X: np.ndarray,
    y: np.ndarray,
    C: float = 1.0,
    max_iter: int = 100,
    tol: float = 1e-10,
) -> Tuple[np.ndarray, float]:
    """
    Exact L2-regularized Logistic Regression via damped Newton-Raphson (IRLS),
    matching scikit-learn's objective:
        min_{w, b} sum_i log(1 + exp(-y'_i (x_i^T w + b))) + (1 / (2*C)) ||w||_2^2
    Note: intercept b is unpenalized (exact sklearn convention).
    """
    n, d = X.shape
    X_aug = np.hstack([X, np.ones((n, 1), dtype=np.float64)])
    theta = np.zeros(d + 1, dtype=np.float64)
    lam = 1.0 / float(C)
    reg_mat = np.diag([lam] * d + [0.0])

    for _ in range(max_iter):
        logits = X_aug @ theta
        p = sigmoid(logits)
        w = np.clip(p * (1.0 - p), 1e-9, None)
        grad = X_aug.T @ (p - y) + reg_mat @ theta
        H = (X_aug.T * w) @ X_aug + reg_mat + 1e-12 * np.eye(d + 1)
        step = np.linalg.solve(H, grad)
        theta -= step
        if float(np.linalg.norm(step)) < tol:
            break

    return theta[:d], float(theta[d])


def predict_proba_logreg(X: np.ndarray, coef: np.ndarray, intercept: float) -> np.ndarray:
    return sigmoid(X @ coef + intercept)


def roc_auc_score(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Exact ROC-AUC via mid-rank Mann-Whitney U (handles ties identically to sklearn)."""
    y_true = np.asarray(y_true, dtype=np.int64)
    y_score = np.asarray(y_score, dtype=np.float64)
    n_pos = int(np.sum(y_true == 1))
    n_neg = int(np.sum(y_true == 0))
    if n_pos == 0 or n_neg == 0:
        return 0.5
    order = np.argsort(y_score)
    sorted_scores = y_score[order]
    ranks = np.empty(len(y_score), dtype=np.float64)
    i = 0
    while i < len(sorted_scores):
        j = i
        while j + 1 < len(sorted_scores) and sorted_scores[j + 1] == sorted_scores[i]:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0  # 1-based mid-rank
        ranks[order[i : j + 1]] = avg_rank
        i = j + 1
    sum_pos_ranks = float(np.sum(ranks[y_true == 1]))
    auc = (sum_pos_ranks - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)
    return float(auc)


def average_precision_score(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Exact PR-AUC (Average Precision) matching sklearn.metrics.average_precision_score."""
    y_true = np.asarray(y_true, dtype=np.int64)
    y_score = np.asarray(y_score, dtype=np.float64)
    n_pos = int(np.sum(y_true == 1))
    if n_pos == 0:
        return 0.0
    order = np.argsort(-y_score, kind="mergesort")
    y_sorted = y_true[order]
    s_sorted = y_score[order]
    # Group distinct thresholds
    distinct_idx = np.where(np.diff(s_sorted) != 0)[0]
    threshold_idxs = np.r_[distinct_idx, len(y_sorted) - 1]
    tps = np.cumsum(y_sorted)[threshold_idxs]
    fps = (1 + threshold_idxs) - tps
    precisions = tps / (tps + fps)
    recalls = tps / n_pos
    recalls_prev = np.r_[0.0, recalls[:-1]]
    return float(np.sum((recalls - recalls_prev) * precisions))


def classification_metrics(y_true: np.ndarray, y_score: np.ndarray, threshold: float) -> Dict[str, Any]:
    y_pred = (y_score >= threshold).astype(np.int64)
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    acc = (tp + tn) / len(y_true)
    brier = float(np.mean((y_score - y_true) ** 2))
    return {
        "threshold": round(float(threshold), 4),
        "precision_pct": round(prec * 100.0, 2),
        "recall_pct": round(rec * 100.0, 2),
        "f1_pct": round(f1 * 100.0, 2),
        "accuracy_pct": round(acc * 100.0, 2),
        "accuracy_95ci": wilson_ci(tp + tn, len(y_true)),
        "roc_auc": round(roc_auc_score(y_true, y_score), 4),
        "pr_auc": round(average_precision_score(y_true, y_score), 4),
        "brier_score": round(brier, 4),
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
    }


def tune_threshold_f1(y_true: np.ndarray, y_score: np.ndarray) -> float:
    candidates = np.unique(np.round(y_score, 6))
    best_t, best_f1 = 0.5, -1.0
    for t in candidates:
        y_pred = (y_score >= t).astype(np.int64)
        tp = int(np.sum((y_true == 1) & (y_pred == 1)))
        fp = int(np.sum((y_true == 0) & (y_pred == 1)))
        fn = int(np.sum((y_true == 1) & (y_pred == 0)))
        f1 = (2 * tp) / (2 * tp + fp + fn) if (2 * tp + fp + fn) > 0 else 0.0
        if f1 > best_f1 or (f1 == best_f1 and abs(t - 0.5) < abs(best_t - 0.5)):
            best_f1 = f1
            best_t = float(t)
    return best_t


def stratified_kfold_indices(y: np.ndarray, n_splits: int = 5, seed: int = 42) -> List[Tuple[np.ndarray, np.ndarray]]:
    rng = np.random.default_rng(seed)
    pos_idx = np.where(y == 1)[0].copy()
    neg_idx = np.where(y == 0)[0].copy()
    rng.shuffle(pos_idx)
    rng.shuffle(neg_idx)
    pos_folds = np.array_split(pos_idx, n_splits)
    neg_folds = np.array_split(neg_idx, n_splits)
    splits = []
    all_idx = np.arange(len(y))
    for k in range(n_splits):
        val_idx = np.sort(np.concatenate([pos_folds[k], neg_folds[k]]))
        train_mask = np.ones(len(y), dtype=bool)
        train_mask[val_idx] = False
        train_idx = all_idx[train_mask]
        splits.append((train_idx, val_idx))
    return splits


def paired_bootstrap_test(
    y_true: np.ndarray,
    scores_a: np.ndarray,
    preds_a: np.ndarray,
    scores_b: np.ndarray,
    preds_b: np.ndarray,
    n_resamples: int = 10000,
    seed: int = 42,
) -> Dict[str, Any]:
    """Two-sided Paired Bootstrap test (Koehn 2004) comparing Model A vs Model B on F1 and ROC-AUC."""
    rng = np.random.default_rng(seed)
    n = len(y_true)
    diff_f1 = np.empty(n_resamples, dtype=np.float64)
    diff_auc = np.empty(n_resamples, dtype=np.float64)

    def _f1(yt, yp):
        tp = np.sum((yt == 1) & (yp == 1))
        fp = np.sum((yt == 0) & (yp == 1))
        fn = np.sum((yt == 1) & (yp == 0))
        d = 2 * tp + fp + fn
        return (2.0 * tp / d) if d > 0 else 0.0

    obs_f1 = (_f1(y_true, preds_a) - _f1(y_true, preds_b)) * 100.0
    obs_auc = roc_auc_score(y_true, scores_a) - roc_auc_score(y_true, scores_b)

    for b in range(n_resamples):
        idx = rng.integers(0, n, size=n)
        yt = y_true[idx]
        diff_f1[b] = (_f1(yt, preds_a[idx]) - _f1(yt, preds_b[idx])) * 100.0
        diff_auc[b] = roc_auc_score(yt, scores_a[idx]) - roc_auc_score(yt, scores_b[idx])

    p_f1 = 2.0 * min(float(np.mean(diff_f1 <= 0.0)), float(np.mean(diff_f1 >= 0.0)))
    p_auc = 2.0 * min(float(np.mean(diff_auc <= 0.0)), float(np.mean(diff_auc >= 0.0)))
    return {
        "n_resamples": n_resamples,
        "delta_f1_pct": round(float(obs_f1), 2),
        "delta_f1_ci95_pct": [round(float(np.percentile(diff_f1, 2.5)), 2), round(float(np.percentile(diff_f1, 97.5)), 2)],
        "p_value_f1_two_sided": round(min(1.0, p_f1), 4),
        "delta_roc_auc": round(float(obs_auc), 4),
        "delta_roc_auc_ci95": [round(float(np.percentile(diff_auc, 2.5)), 4), round(float(np.percentile(diff_auc, 97.5)), 4)],
        "p_value_roc_auc_two_sided": round(min(1.0, p_auc), 4),
    }


def run_cv_logreg(
    X: np.ndarray,
    y: np.ndarray,
    feature_names: List[str],
    splits: List[Tuple[np.ndarray, np.ndarray]],
    C: float = 1.0,
) -> Dict[str, Any]:
    oof_probs = np.zeros(len(y), dtype=np.float64)
    oof_preds_tuned = np.zeros(len(y), dtype=np.int64)
    fold_coefs_std = []
    fold_coefs_raw = []
    fold_intercepts_raw = []
    fold_thresholds = []
    fold_aucs = []

    for train_idx, val_idx in splits:
        X_tr, y_tr = X[train_idx], y[train_idx]
        X_va, y_va = X[val_idx], y[val_idx]

        # Standardize strictly inside training fold
        mu = X_tr.mean(axis=0)
        sigma = X_tr.std(axis=0)
        sigma = np.where(sigma < 1e-8, 1.0, sigma)
        X_tr_s = (X_tr - mu) / sigma
        X_va_s = (X_va - mu) / sigma

        coef_s, b_s = fit_l2_logistic_regression(X_tr_s, y_tr, C=C)
        # Convert standardized weights back to original [0, 1] feature scale for interpretability
        coef_raw = coef_s / sigma
        b_raw = b_s - float(np.sum(coef_s * mu / sigma))

        p_tr = predict_proba_logreg(X_tr_s, coef_s, b_s)
        p_va = predict_proba_logreg(X_va_s, coef_s, b_s)
        t_opt = tune_threshold_f1(y_tr, p_tr)

        oof_probs[val_idx] = p_va
        oof_preds_tuned[val_idx] = (p_va >= t_opt).astype(np.int64)
        fold_coefs_std.append(coef_s)
        fold_coefs_raw.append(coef_raw)
        fold_intercepts_raw.append(b_raw)
        fold_thresholds.append(t_opt)
        fold_aucs.append(roc_auc_score(y_va, p_va))

    fold_coefs_std = np.array(fold_coefs_std)
    fold_coefs_raw = np.array(fold_coefs_raw)

    # Compute relative L1-normalized weights (both signed and abs-normalized) across folds
    abs_norm = np.abs(fold_coefs_raw) / np.maximum(np.sum(np.abs(fold_coefs_raw), axis=1, keepdims=True), 1e-12)
    abs_norm_std = np.abs(fold_coefs_std) / np.maximum(np.sum(np.abs(fold_coefs_std), axis=1, keepdims=True), 1e-12)

    # Evaluate OOF at default 0.50 AND CV-tuned per-fold thresholds
    m_05 = classification_metrics(y, oof_probs, threshold=0.50)

    tp = int(np.sum((y == 1) & (oof_preds_tuned == 1)))
    fp = int(np.sum((y == 0) & (oof_preds_tuned == 1)))
    tn = int(np.sum((y == 0) & (oof_preds_tuned == 0)))
    fn = int(np.sum((y == 1) & (oof_preds_tuned == 0)))
    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    m_tuned = {
        "mean_fold_threshold": round(float(np.mean(fold_thresholds)), 4),
        "precision_pct": round(prec * 100.0, 2),
        "recall_pct": round(rec * 100.0, 2),
        "f1_pct": round(f1 * 100.0, 2),
        "accuracy_pct": round((tp + tn) / len(y) * 100.0, 2),
        "accuracy_95ci": wilson_ci(tp + tn, len(y)),
        "roc_auc": round(roc_auc_score(y, oof_probs), 4),
        "pr_auc": round(average_precision_score(y, oof_probs), 4),
        "brier_score": round(float(np.mean((oof_probs - y) ** 2)), 4),
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
    }

    return {
        "C": C,
        "feature_names": feature_names,
        "oof_metrics_at_0_50": m_05,
        "oof_metrics_cv_tuned_threshold": m_tuned,
        "fold_roc_auc_mean": round(float(np.mean(fold_aucs)), 4),
        "fold_roc_auc_std": round(float(np.std(fold_aucs, ddof=1)), 4),
        "learned_weights_raw_scale": {
            fn: {
                "mean": round(float(fold_coefs_raw[:, i].mean()), 4),
                "std": round(float(fold_coefs_raw[:, i].std(ddof=1)), 4),
                "abs_share_mean": round(float(abs_norm[:, i].mean()), 4),
            }
            for i, fn in enumerate(feature_names)
        },
        "learned_weights_standardized": {
            fn: {
                "mean": round(float(fold_coefs_std[:, i].mean()), 4),
                "std": round(float(fold_coefs_std[:, i].std(ddof=1)), 4),
                "abs_share_mean": round(float(abs_norm_std[:, i].mean()), 4),
            }
            for i, fn in enumerate(feature_names)
        },
        "intercept_raw_mean": round(float(np.mean(fold_intercepts_raw)), 4),
        "oof_probs": oof_probs,
        "oof_preds_05": (oof_probs >= 0.50).astype(np.int64),
        "oof_preds_tuned": oof_preds_tuned,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=PROJECT_ROOT / "data" / "audit" / "veracity_eval_200.jsonl")
    parser.add_argument("--episodes-root", type=Path, default=PROJECT_ROOT / "data" / "raw" / "episodes")
    parser.add_argument("--weather-cache", type=Path, default=PROJECT_ROOT / "results" / "v2_experiments" / ".open_meteo_cache.json")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "results" / "v2_experiments" / "veracity_logreg_200.json")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    eval_rows = [json.loads(line) for line in args.data.read_text(encoding="utf-8").splitlines() if line.strip()]
    print(f"[1/4] Loaded {len(eval_rows)} labeled veracity evaluation posts from {args.data}")

    print("[2/4] Replaying chronological raw episodes & querying Open-Meteo Archive via VeracityChecker...")
    items, extract_meta = extract_features_chronological(eval_rows, args.episodes_root, args.weather_cache)
    print("      Extraction metadata:", json.dumps(extract_meta, ensure_ascii=False))

    y = np.array([x["is_real_flood"] for x in items], dtype=np.int64)
    X3 = np.array([[x["content_score"], x["weather_score"], x["consensus_score"]] for x in items], dtype=np.float64)
    X5 = np.array(
        [[x["content_score"], x["weather_score"], x["consensus_score"], x["passes_text_guard"], x["has_hcmc_geo"]] for x in items],
        dtype=np.float64,
    )
    handcrafted = np.array([x["handcrafted_score"] for x in items], dtype=np.float64)
    splits = stratified_kfold_indices(y, n_splits=5, seed=args.seed)

    # Feature distribution diagnostics (POS vs NEG)
    feat_names3 = ["content_score", "weather_score", "consensus_score"]
    feature_diagnostics = {}
    for i, fn in enumerate(feat_names3):
        pos_vals = X3[y == 1, i]
        neg_vals = X3[y == 0, i]
        feature_diagnostics[fn] = {
            "pos_mean": round(float(pos_vals.mean()), 4),
            "pos_std": round(float(pos_vals.std(ddof=1)), 4),
            "neg_mean": round(float(neg_vals.mean()), 4),
            "neg_std": round(float(neg_vals.std(ddof=1)), 4),
            "single_feature_roc_auc": round(roc_auc_score(y, X3[:, i]), 4),
        }

    # 1. Handcrafted baseline (0.40 / 0.35 / 0.25)
    hc_confirmed_075 = classification_metrics(y, handcrafted, threshold=0.75)
    hc_suspect_065 = classification_metrics(y, handcrafted, threshold=0.65)
    hc_suspect_050 = classification_metrics(y, handcrafted, threshold=0.50)

    # Fair CV-tuned threshold for handcrafted score (tuned strictly on train folds)
    hc_oof_preds_tuned = np.zeros(len(y), dtype=np.int64)
    hc_fold_ts = []
    for tr_idx, va_idx in splits:
        t_hc = tune_threshold_f1(y[tr_idx], handcrafted[tr_idx])
        hc_fold_ts.append(t_hc)
        hc_oof_preds_tuned[va_idx] = (handcrafted[va_idx] >= t_hc).astype(np.int64)
    tp = int(np.sum((y == 1) & (hc_oof_preds_tuned == 1)))
    fp = int(np.sum((y == 0) & (hc_oof_preds_tuned == 1)))
    tn = int(np.sum((y == 0) & (hc_oof_preds_tuned == 0)))
    fn = int(np.sum((y == 1) & (hc_oof_preds_tuned == 0)))
    p_h = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    r_h = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1_h = (2 * p_h * r_h / (p_h + r_h)) if (p_h + r_h) > 0 else 0.0
    hc_cv_tuned = {
        "mean_fold_threshold": round(float(np.mean(hc_fold_ts)), 4),
        "precision_pct": round(p_h * 100.0, 2),
        "recall_pct": round(r_h * 100.0, 2),
        "f1_pct": round(f1_h * 100.0, 2),
        "accuracy_pct": round((tp + tn) / len(y) * 100.0, 2),
        "accuracy_95ci": wilson_ci(tp + tn, len(y)),
        "roc_auc": round(roc_auc_score(y, handcrafted), 4),
        "pr_auc": round(average_precision_score(y, handcrafted), 4),
        "brier_score": round(float(np.mean((handcrafted - y) ** 2)), 4),
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
    }

    print("[3/4] Running 5-Fold Stratified CV Logistic Regression (C=1.0, C=0.1, C=10.0 + diagnostic ablation)...")
    lr3_c1 = run_cv_logreg(X3, y, feat_names3, splits, C=1.0)
    lr3_c01 = run_cv_logreg(X3, y, feat_names3, splits, C=0.1)
    lr3_c10 = run_cv_logreg(X3, y, feat_names3, splits, C=10.0)
    lr5_ablation = run_cv_logreg(
        X5, y, feat_names3 + ["passes_text_guard", "has_hcmc_geo"], splits, C=1.0
    )

    print("[4/4] Running Paired Bootstrap significance tests (10,000 resamples, seed=42)...")
    boot_lr3_vs_hc075 = paired_bootstrap_test(
        y, lr3_c1["oof_probs"], lr3_c1["oof_preds_05"], handcrafted, (handcrafted >= 0.75).astype(np.int64), 10000, args.seed
    )
    boot_lr3_vs_hc_tuned = paired_bootstrap_test(
        y, lr3_c1["oof_probs"], lr3_c1["oof_preds_05"], handcrafted, hc_oof_preds_tuned, 10000, args.seed
    )
    boot_lr5_vs_lr3 = paired_bootstrap_test(
        y, lr5_ablation["oof_probs"], lr5_ablation["oof_preds_05"], lr3_c1["oof_probs"], lr3_c1["oof_preds_05"], 10000, args.seed
    )

    # Subtype breakdown for handcrafted (>=0.75, CV-tuned), LR-3 (@0.50), and LR-5 (@0.50)
    subtype_breakdown = {}
    subtypes = sorted(set(x["subtype"] for x in items))
    for st in subtypes:
        idxs = [i for i, x in enumerate(items) if x["subtype"] == st]
        yt = y[idxs]
        is_pos = int(yt[0]) == 1
        subtype_breakdown[st] = {
            "n": len(idxs),
            "true_label": int(yt[0]),
            "mean_content_score": round(float(X3[idxs, 0].mean()), 4),
            "mean_weather_score": round(float(X3[idxs, 1].mean()), 4),
            "mean_consensus_score": round(float(X3[idxs, 2].mean()), 4),
            "mean_handcrafted_score": round(float(handcrafted[idxs].mean()), 4),
            "hc_075_correct_pct": round(float(np.mean((handcrafted[idxs] >= 0.75).astype(int) == yt) * 100.0), 2),
            "hc_tuned_correct_pct": round(float(np.mean(hc_oof_preds_tuned[idxs] == yt) * 100.0), 2),
            "lr3_050_correct_pct": round(float(np.mean(lr3_c1["oof_preds_05"][idxs] == yt) * 100.0), 2),
            "lr5_050_correct_pct": round(float(np.mean(lr5_ablation["oof_preds_05"][idxs] == yt) * 100.0), 2),
            "metric_meaning": "Recall (TPR)" if is_pos else "Specificity (TNR)",
        }

    # Strip numpy arrays before JSON dump
    def clean_lr_dict(d):
        return {k: v for k, v in d.items() if not isinstance(v, np.ndarray)}

    # Attach OOF probabilities to per-item records
    for i, it in enumerate(items):
        it["lr3_oof_prob"] = round(float(lr3_c1["oof_probs"][i]), 4)
        it["lr5_oof_prob"] = round(float(lr5_ablation["oof_probs"][i]), 4)

    report = {
        "eval_file": str(args.data),
        "n_samples": len(items),
        "class_balance": {"real_flood_1": int(np.sum(y == 1)), "non_flood_0": int(np.sum(y == 0))},
        "cv_protocol": "5-fold Stratified CV (seed=42), per-fold z-score standardization fit on train fold only",
        "extraction_metadata": extract_meta,
        "feature_diagnostics": feature_diagnostics,
        "handcrafted_040_035_025": {
            "weights": {"content_score": 0.40, "weather_score": 0.35, "consensus_score": 0.25},
            "at_confirmed_0_75": hc_confirmed_075,
            "at_suspect_0_65": hc_suspect_065,
            "at_suspect_0_50": hc_suspect_050,
            "at_cv_tuned_threshold": hc_cv_tuned,
        },
        "logistic_regression_3features_C1": clean_lr_dict(lr3_c1),
        "logistic_regression_3features_sensitivity": {
            "C_0_1": clean_lr_dict(lr3_c01),
            "C_10_0": clean_lr_dict(lr3_c10),
        },
        "diagnostic_ablation_5features_with_upstream_guards_C1": clean_lr_dict(lr5_ablation),
        "paired_bootstrap_10000": {
            "lr3_at_050_vs_handcrafted_075": boot_lr3_vs_hc075,
            "lr3_at_050_vs_handcrafted_cv_tuned": boot_lr3_vs_hc_tuned,
            "lr5_upstream_vs_lr3": boot_lr5_vs_lr3,
        },
        "subtype_breakdown": subtype_breakdown,
        "per_item_features": items,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Compact console summary
    summary = {k: report[k] for k in report if k != "per_item_features"}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"\n[+] Saved full Veracity Logistic Regression report -> {args.out}")


if __name__ == "__main__":
    main()
