#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/benchmarks/benchmark_llm_eval.py
--------------------------------------------------------------------------------
Independent Academic Benchmark Evaluation for Large Language Models (LLMs):
  1. Google Gemma-4-26B-A4B (MoE 26B, id: gemma-4-26b)
  2. Qwen3.8-27B (Dense Reasoning 27B, id: qwen3.8-27b)

Supports both:
  • SemEval V2 / aste_v3_format `.txt` (`data/processed/aste_v3_format/test_triplets.txt`, 1,025 samples, 1,278 triplets, 69 empty `[]`)
  • Legacy V3 JSON (`data/processed/splits/test.json`, 462 samples)

Metrics computed (via AI/adapters/semeval_v2_loader.compute_semeval_v2_metrics):
  • Triplet Strict Match (Precision, Recall, F1)
  • Aspect Span Match (Precision, Recall, F1)
  • Opinion Span Match (Precision, Recall, F1)
  • Polarity Per Class (NEG, POS, NEU) + Macro Polarity F1
  • Empty_Samples (Empty_Rejection_Accuracy, Empty_Hallucinated, Empty_Rejection_F1)
  • Also logs Surface_Text_Triplet_F1 for text-level diagnostics
"""

import os
import sys
import re
import json
import time
import socket
import argparse
import requests
import urllib3
import concurrent.futures
from typing import Dict, Any, List, Optional, Tuple

urllib3.disable_warnings()

# ---------------------------------------------------------------------------
# DNS MONKEY-PATCH FOR UIT INTERNAL LLM GATEWAY (10.204.2.6)
# ---------------------------------------------------------------------------
_orig_getaddrinfo = socket.getaddrinfo


def _custom_getaddrinfo(host, port, *args, **kwargs):
    if host == "llm.uit.edu.vn":
        return _orig_getaddrinfo("10.204.2.6", port, *args, **kwargs)
    return _orig_getaddrinfo(host, port, *args, **kwargs)


socket.getaddrinfo = _custom_getaddrinfo

# ---------------------------------------------------------------------------
# PATHS & SHARED LOADER
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
try:
    import core.config  # noqa: F401 - loads local .env if present
except Exception:
    pass

from AI.adapters.semeval_v2_loader import (
    DEFAULT_ASTE_V3_TEST_FILE,
    compute_empty_sample_metrics,
    compute_semeval_v2_metrics,
    load_semeval_v2_items,
    resolve_test_file,
)

API_KEY = os.environ.get("UIT_LLM_API_KEY", "").strip()

LLM_CONFIGS = {
    "gemma": {
        "display_name": "Gemma-4-26B",
        "model_id": "gemma-4-26b",
        "url": "https://llm.uit.edu.vn/gemma/v1/chat/completions",
        "max_tokens": 512,
        "temperature": 0.0,
        "output_dir": os.path.join(PROJECT_ROOT, "AI", "llm", "gemma_26b"),
        "timeout": 45,
    },
    "qwen": {
        "display_name": "Qwen3.8-27B",
        "model_id": "qwen3.8-27b",
        "url": "https://llm.uit.edu.vn/qwen/v1/chat/completions",
        "max_tokens": 2048,
        "temperature": 0.0,
        "output_dir": os.path.join(PROJECT_ROOT, "AI", "llm", "qwen_27b"),
        "timeout": 120,
    },
}

# ---------------------------------------------------------------------------
# SYSTEM PROMPT ALIGNED TO ASTE_V3_FORMAT GUIDELINES
# ---------------------------------------------------------------------------
ASTE_V3_SYSTEM_PROMPT = """Bạn là chuyên gia trích xuất bộ ba ASTE (Aspect–Opinion–Polarity Triplet Extraction) theo chuẩn SemEval ASTE-V2 cho dữ liệu ngập lụt đô thị tại TP. Hồ Chí Minh.

NHIỆM VỤ: Phân tích câu đầu vào và trích xuất TẤT CẢ bộ ba {"aspect", "opinion", "polarity"}.

1. "aspect" — thực thể địa lý / hạ tầng đô thị bị ảnh hưởng tại TP.HCM:
   • Tên đường, hẻm, cầu, hầm chui, giao lộ, bến xe, khu vực cụ thể (ví dụ: "Đinh Bộ Lĩnh", "Trần Xuân Soạn", "Nguyễn Hữu Cảnh", "hầm chui An Phú", "Bến xe Miền Đông").
   • Quận, huyện, phường, TP. Thủ Đức hoặc địa danh bao trùm ("TP. Hồ Chí Minh", "TPHCM", "Sài Gòn") — dùng làm Fallback khi bài phản ánh tình trạng ngập chung tại TP.HCM nhưng không nêu tên đường cụ thể.
   • Khi câu liệt kê nhiều tuyến đường cùng chịu một trạng thái ngập, BẮT BUỘC tách thành từng bộ ba riêng lẻ (1 đường = 1 bộ ba), KHÔNG gom nhiều tên đường vào một aspect.
   • Không lấy giới từ thừa ở đầu ("tại", "trên", "ở", "đoạn", "đường" nếu chỉ là tiền tố chung trừ khi là tên riêng như "hầm chui", "cầu", "Bến xe").

2. "opinion" — cụm từ nguyên văn mô tả trạng thái ngập lụt, giao thông, thoát nước hoặc phục hồi của aspect:
   • Ví dụ NEG: "ngập sâu", "ngập nửa bánh xe", "chết máy hàng loạt", "ùn tắc kéo dài", "nước vẫn rút rất chậm".
   • Ví dụ POS: "nước đã rút hết", "khô ráo trở lại", "giao thông thông thoáng", "cống bơm hoạt động hiệu quả".
   • Ví dụ NEU: "triều cường đạt đỉnh 1,65m", "dự báo mưa lớn", "có thể ngập sâu trên 30 cm", đo đạc mực nước khách quan hoặc câu hỏi thông tin.

3. "polarity" — CHỈ CHỌN 1 TRONG 3 NHÃN:
   • "NEG": ngập úng, kẹt xe, hư hại, bất tiện, phàn nàn, cảnh báo tiêu cực đang diễn ra.
   • "POS": nước đã rút, hết ngập, giao thông trở lại bình thường, khắc phục/hỗ trợ tích cực.
   • "NEU": dự báo thời tiết/triều cường chưa xảy ra, số liệu đo đạc trung tính, câu hỏi thăm dò.

4. QUY TẮC LOẠI BỎ (TRẢ VỀ []):
   • Trả về [] nếu bài viết KHÔNG liên quan ngập lụt đô thị TP.HCM (ví dụ: xảy ra ở tỉnh/thành phố khác như Hà Nội, Cần Thơ, Đà Nẵng; quảng cáo rao vặt; meme/hài hước/thơ chế; mẹo vặt kỹ thuật chung không gắn sự kiện ngập tại TP.HCM).

QUY TẮC ĐỊNH DẠNG BẮT BUỘC:
• "aspect" và "opinion" PHẢI là chuỗi con NGUYÊN VĂN trích trực tiếp từ câu đầu vào (giữ nguyên dấu, chữ hoa/thường, teencode).
• Chỉ trả về ĐÚNG MỘT MẢNG JSON hợp lệ, KHÔNG bọc ```json```, KHÔNG giải thích thêm:
  [{"aspect": "...", "opinion": "...", "polarity": "NEG"|"POS"|"NEU"}]
• Nếu không có bộ ba hợp lệ nào → trả về chính xác: []"""


# ---------------------------------------------------------------------------
# OUTPUT PARSER
# ---------------------------------------------------------------------------
def parse_llm_triplets(raw_text: str) -> List[Tuple[str, str, str]]:
    triplets: List[Tuple[str, str, str]] = []
    if not raw_text or not raw_text.strip():
        return triplets

    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```(?:json)?", "", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"```$", "", cleaned, flags=re.MULTILINE).strip()

    # Handle explicit empty JSON array
    if cleaned == "[]":
        return []

    # 1. Try last JSON array in response (important when reasoning precedes final answer)
    json_matches = re.findall(r"\[\s*(?:\{.*?\}\s*,?\s*)*\]", cleaned, re.DOTALL)
    for cand in reversed(json_matches):
        try:
            parsed = json.loads(cand)
            if isinstance(parsed, list):
                if len(parsed) == 0:
                    return []
                out = []
                for item in parsed:
                    if isinstance(item, dict):
                        asp = str(item.get("aspect", "")).strip()
                        opi = str(item.get("opinion", "")).strip()
                        pol = str(item.get("polarity", "NEG")).strip().upper()
                        if pol not in ("POS", "NEG", "NEU"):
                            pol = "NEG"
                        if asp and opi:
                            out.append((asp, opi, pol))
                if out:
                    return out
        except Exception:
            continue

    # 2. Fallback: individual JSON objects
    obj_matches = re.findall(
        r"\{\s*\"aspect\"\s*:\s*\"(.*?)\"\s*,\s*\"opinion\"\s*:\s*\"(.*?)\"\s*,\s*\"polarity\"\s*:\s*\"(.*?)\"\s*\}",
        cleaned,
        re.DOTALL,
    )
    if obj_matches:
        for asp, opi, pol in obj_matches:
            pol_clean = pol.strip().upper()
            if pol_clean not in ("POS", "NEG", "NEU"):
                pol_clean = "NEG"
            if asp.strip() and opi.strip():
                triplets.append((asp.strip(), opi.strip(), pol_clean))
        if triplets:
            return triplets

    # 3. Fallback: tuple format (aspect | opinion | polarity)
    tuple_matches = re.findall(
        r"\(\s*([^|,\)]+?)\s*[|,]\s*([^|,\)]+?)\s*[|,]\s*(POS|NEG|NEU)\s*\)",
        cleaned,
        re.IGNORECASE,
    )
    for asp, opi, pol in tuple_matches:
        if asp.strip() and opi.strip():
            triplets.append((asp.strip(), opi.strip(), pol.strip().upper()))
    if triplets:
        return triplets

    # 4. Fallback: tolerant partial JSON fields
    tolerant_matches = re.findall(
        r"\"aspect\"\s*:\s*\"(.*?)\"\s*,\s*\"opinion\"\s*:\s*\"(.*?)\"\s*,\s*\"polarity\"\s*:\s*\"(.*?)\"",
        cleaned,
        re.DOTALL,
    )
    for asp, opi, pol in tolerant_matches:
        pol_clean = pol.strip().upper()
        if pol_clean not in ("POS", "NEG", "NEU"):
            pol_clean = "NEG"
        if asp.strip() and opi.strip():
            triplets.append((asp.strip(), opi.strip(), pol_clean))

    return triplets


# ---------------------------------------------------------------------------
# PHRASE -> 0-BASED TOKEN INDEX ALIGNMENT (FOR SEMEVAL V2 STRICT EVALUATION)
# ---------------------------------------------------------------------------
def _norm_char_seq(text: str) -> str:
    return re.sub(r"\s+", "", text).lower()


def find_all_span_occurrences(tokens: List[str], phrase: str) -> List[Tuple[int, ...]]:
    """Find all contiguous 0-based word-index spans in `tokens` matching `phrase`.

    1) Exact token sequence match (case-insensitive)
    2) Whitespace-normalized character match across contiguous token slices
       (tolerates minor punctuation spacing diffs like 'TP.HCM' vs 'TP. HCM').
    """
    p_toks = phrase.strip().split()
    if not p_toks or not tokens:
        return []

    n = len(tokens)
    m = len(p_toks)
    toks_lower = [t.lower() for t in tokens]
    p_lower = [t.lower() for t in p_toks]

    exact: List[Tuple[int, ...]] = []
    for i in range(n - m + 1):
        if toks_lower[i : i + m] == p_lower:
            exact.append(tuple(range(i, i + m)))
    if exact:
        return exact

    # Character-concatenated match across token boundaries
    target = _norm_char_seq(phrase)
    if not target:
        return []
    tok_norms = [_norm_char_seq(t) for t in tokens]
    fuzzy: List[Tuple[int, ...]] = []
    for i in range(n):
        acc = ""
        for j in range(i, n):
            acc += tok_norms[j]
            if acc == target:
                fuzzy.append(tuple(range(i, j + 1)))
                break
            if len(acc) >= len(target):
                break
    return fuzzy


def align_text_triplets_to_indices(
    tokens: List[str], text_triplets: List[Tuple[str, str, str]]
) -> Tuple[List[Tuple[Tuple[int, ...], Tuple[int, ...], str]], int]:
    """Align predicted `(aspect_str, opinion_str, pol)` to SemEval-V2 index triplets.

    Returns `(aligned_triplets, unaligned_count)`.
    When a phrase appears multiple times, chooses the nearest `(aspect, opinion)` pair.
    """
    aligned: List[Tuple[Tuple[int, ...], Tuple[int, ...], str]] = []
    seen = set()
    unaligned = 0

    for asp_s, opi_s, pol in text_triplets:
        a_cands = find_all_span_occurrences(tokens, asp_s)
        o_cands = find_all_span_occurrences(tokens, opi_s)
        if not a_cands or not o_cands:
            unaligned += 1
            continue

        # Pick closest non-overlapping pair (fall back to closest overall)
        best_pair: Optional[Tuple[Tuple[int, ...], Tuple[int, ...]]] = None
        best_dist = float("inf")
        for a in a_cands:
            a_mid = 0.5 * (a[0] + a[-1])
            for o in o_cands:
                if set(a) & set(o):
                    continue
                dist = abs(a_mid - 0.5 * (o[0] + o[-1]))
                if dist < best_dist:
                    best_dist = dist
                    best_pair = (a, o)
        if best_pair is None:
            best_pair = (a_cands[0], o_cands[0])

        pol_u = pol.strip().upper()
        if pol_u not in ("POS", "NEG", "NEU"):
            pol_u = "NEG"
        key = (best_pair[0], best_pair[1], pol_u)
        if key not in seen:
            seen.add(key)
            aligned.append(key)

    return aligned, unaligned


# ---------------------------------------------------------------------------
# EVALUATION (SEMEVAL V2 INDEX METRICS + TEXT-LEVEL DIAGNOSTICS)
# ---------------------------------------------------------------------------
def _prf(gold: int, pred: int, correct: int) -> Tuple[float, float, float]:
    p = (correct / pred * 100.0) if pred > 0 else 0.0
    r = (correct / gold * 100.0) if gold > 0 else 0.0
    f = (2.0 * p * r / (p + r)) if (p + r) > 0 else 0.0
    return round(p, 2), round(r, 2), round(f, 2)


def evaluate_aste_v3(
    gold_items: List[Dict[str, Any]], predictions: List[Dict[str, Any]]
) -> Dict[str, Any]:
    pred_map = {p["id"]: p for p in predictions}

    all_gold_idx = []
    all_pred_idx = []
    total_unaligned = 0
    total_truncated_empty = 0

    # Also compute surface-text Strict Triplet F1
    n_g_txt = n_p_txt = n_c_txt = 0

    for item in gold_items:
        tokens = item["tokens"]
        g_idx = item["semeval_triplets"]
        all_gold_idx.append(g_idx)

        pred_entry = pred_map.get(item["id"], {})
        pred_text_triplets = pred_entry.get("predicted_triplets", [])
        if not pred_entry.get("raw_response", "").strip() and pred_entry.get("reasoning", "").strip():
            total_truncated_empty += 1

        p_idx, unal = align_text_triplets_to_indices(tokens, pred_text_triplets)
        total_unaligned += unal
        all_pred_idx.append(p_idx)

        # Surface-text comparison (whitespace-normalized lowercase)
        g_txt = {
            (
                _norm_char_seq(" ".join(tokens[i] for i in a)),
                _norm_char_seq(" ".join(tokens[i] for i in o)),
                p.upper(),
            )
            for a, o, p in g_idx
        }
        p_txt = {
            (_norm_char_seq(a), _norm_char_seq(o), p.upper())
            for a, o, p in pred_text_triplets
        }
        n_g_txt += len(g_txt)
        n_p_txt += len(p_txt)
        n_c_txt += len(g_txt & p_txt)

    metrics = compute_semeval_v2_metrics(all_gold_idx, all_pred_idx)
    tp, tr, tf = _prf(n_g_txt, n_p_txt, n_c_txt)
    metrics["Surface_Text_Triplet_Match"] = {
        "Precision": tp,
        "Recall": tr,
        "F1": tf,
        "Gold": n_g_txt,
        "Predicted": n_p_txt,
        "Correct": n_c_txt,
    }
    metrics["Alignment_Stats"] = {
        "Unaligned_Predicted_Triplets": total_unaligned,
        "Empty_Content_With_Reasoning": total_truncated_empty,
    }
    return metrics


# ---------------------------------------------------------------------------
# API WORKER
# ---------------------------------------------------------------------------
def call_llm_single(
    cfg: Dict[str, Any], item: Dict[str, Any], max_retries: int = 3
) -> Dict[str, Any]:
    if not API_KEY:
        raise ValueError("Missing UIT_LLM_API_KEY environment variable (set it in .env or shell).")
    text = item["sentence"]
    item_id = item["id"]

    prompt_to_use = ASTE_V3_SYSTEM_PROMPT
    if "qwen" in cfg["model_id"]:
        prompt_to_use += (
            "\n\nLƯU Ý: Suy nghĩ cực kỳ ngắn gọn (tối đa 1–2 câu ngắn) "
            "rồi xuất ngay mảng JSON kết quả."
        )

    payload = {
        "model": cfg["model_id"],
        "messages": [
            {"role": "system", "content": prompt_to_use},
            {"role": "user", "content": text},
        ],
        "temperature": cfg["temperature"],
        "max_tokens": cfg["max_tokens"],
    }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    raw_response = ""
    reasoning_text = ""
    duration = 0.0
    http_status = 0

    for attempt in range(max_retries):
        t0 = time.time()
        try:
            resp = requests.post(
                cfg["url"],
                json=payload,
                headers=headers,
                verify=False,
                timeout=cfg["timeout"],
            )
            duration = time.time() - t0
            http_status = resp.status_code
            if resp.status_code == 200:
                data = resp.json()
                msg = data["choices"][0]["message"]
                raw_response = msg.get("content") or ""
                reasoning_text = msg.get("reasoning") or msg.get("reasoning_content") or ""
                break
            time.sleep(1.5 * (attempt + 1))
        except Exception:
            duration = time.time() - t0
            time.sleep(1.5 * (attempt + 1))

    predicted_triplets = parse_llm_triplets(raw_response)
    if not raw_response.strip() and reasoning_text:
        predicted_triplets = parse_llm_triplets(reasoning_text)

    return {
        "id": item_id,
        "input_text": text,
        "http_status": http_status,
        "raw_response": raw_response,
        "reasoning": reasoning_text,
        "predicted_triplets": predicted_triplets,
        "duration_sec": round(duration, 3),
    }


# ---------------------------------------------------------------------------
# BENCHMARK RUNNER
# ---------------------------------------------------------------------------
def run_llm_benchmark(
    model_key: str,
    test_file: str = DEFAULT_ASTE_V3_TEST_FILE,
    workers: int = 8,
    force: bool = False,
    limit: int = 0,
    tag: str = "aste_v3",
):
    cfg = LLM_CONFIGS[model_key]
    resolved_test = resolve_test_file(test_file)
    test_items = load_semeval_v2_items(resolved_test)
    if limit > 0:
        test_items = test_items[:limit]

    print("=" * 80)
    print(f"🚀 BẮT ĐẦU BENCHMARK LLM: {cfg['display_name']} ({cfg['model_id']})")
    print(f"  • Endpoint URL : {cfg['url']}")
    print(f"  • Test Dataset : {resolved_test} ({len(test_items)} samples)")
    print(f"  • Max Tokens   : {cfg['max_tokens']} | Concurrency: {workers} workers")
    print(f"  • Force Re-run : {force} | Tag: {tag}")
    print("=" * 80, flush=True)

    report_dir = os.path.join(cfg["output_dir"], "test", "benchmark_reports")
    pred_dir = os.path.join(cfg["output_dir"], "test")
    os.makedirs(report_dir, exist_ok=True)
    os.makedirs(pred_dir, exist_ok=True)

    suffix = f"_{tag}" if tag else ""
    cache_file = os.path.join(pred_dir, f"predictions{suffix}.json")
    predictions: List[Dict[str, Any]] = []
    cached_ids = set()

    if force and os.path.exists(cache_file):
        print(f"[*] Force re-run: removing old cache {cache_file}", flush=True)
        os.remove(cache_file)
    elif os.path.exists(cache_file):
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                predictions = json.load(f)
            cached_ids = {p["id"] for p in predictions}
            print(f"[i] Loaded {len(cached_ids)} cached predictions from {cache_file}", flush=True)
        except Exception:
            predictions = []

    remaining_items = [item for item in test_items if item["id"] not in cached_ids]
    print(f"[*] Remaining to query: {len(remaining_items)} / {len(test_items)}", flush=True)

    t_start = time.time()
    if remaining_items:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
            future_to_item = {
                executor.submit(call_llm_single, cfg, item): item
                for item in remaining_items
            }
            done_count = 0
            for future in concurrent.futures.as_completed(future_to_item):
                res = future.result()
                predictions.append(res)
                done_count += 1
                if done_count % 25 == 0 or done_count == len(remaining_items):
                    elapsed = time.time() - t_start
                    speed = done_count / elapsed if elapsed > 0 else 0.0
                    print(
                        f"  • [{cfg['display_name']}] Progress: {done_count}/{len(remaining_items)} "
                        f"({done_count/len(remaining_items)*100:.1f}%) | {speed:.2f} samples/s",
                        flush=True,
                    )
                    with open(cache_file, "w", encoding="utf-8") as f:
                        json.dump(predictions, f, indent=2, ensure_ascii=False)

    total_eval_time = round(time.time() - t_start, 2)
    with open(cache_file, "w", encoding="utf-8") as f:
        json.dump(predictions, f, indent=2, ensure_ascii=False)
    print(f"[+] Saved {len(predictions)} predictions -> {cache_file}", flush=True)

    metrics = evaluate_aste_v3(test_items, predictions)
    metrics["model_name"] = cfg["display_name"]
    metrics["model_id"] = cfg["model_id"]
    metrics["format"] = "semeval_v2"
    metrics["test_file"] = resolved_test
    metrics["num_samples"] = len(test_items)
    metrics["Evaluation_Time_Seconds"] = total_eval_time
    metrics["Samples_Per_Second"] = (
        round(len(remaining_items) / total_eval_time, 2) if total_eval_time > 0 and remaining_items else 0.0
    )

    report_file = os.path.join(report_dir, f"test_report{suffix}.json")
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    print(f"[+] Saved benchmark report -> {report_file}", flush=True)

    tm = metrics["Triplet_Strict_Match"]
    am = metrics["Aspect_Span"]
    om = metrics["Opinion_Span"]
    em = metrics["Empty_Samples"]
    st = metrics["Surface_Text_Triplet_Match"]
    al = metrics["Alignment_Stats"]

    print("\n" + "=" * 75)
    print(f"📊 TEST REPORT: {cfg['display_name']} on {os.path.basename(resolved_test)} ({len(test_items)} samples)")
    print("=" * 75)
    print(f"  • Triplet Strict (Index) : F1={tm['F1']:.2f}% | P={tm['Precision']:.2f}% | R={tm['Recall']:.2f}% [{tm['Correct']}/{tm['Gold']}]")
    print(f"  • Triplet Strict (Text)  : F1={st['F1']:.2f}% | P={st['Precision']:.2f}% | R={st['Recall']:.2f}% [{st['Correct']}/{st['Gold']}]")
    print(f"  • Aspect Span            : F1={am['F1']:.2f}% | P={am['Precision']:.2f}% | R={am['Recall']:.2f}%")
    print(f"  • Opinion Span           : F1={om['F1']:.2f}% | P={om['Precision']:.2f}% | R={om['Recall']:.2f}%")
    print(f"  • Macro Polarity F1      : {metrics['Macro_Polarity_F1']:.2f}%")
    for p_name in ("NEG", "POS", "NEU"):
        pd = metrics["Polarity_Per_Class"][p_name]
        print(f"    - [{p_name}] F1={pd['F1']:.2f}% (P={pd['Precision']:.2f}%, R={pd['Recall']:.2f}%, Gold={pd['Gold']}, Pred={pd['Predicted']})")
    print(
        f"  • Empty [] Rejection     : {em['Empty_Rejection_Accuracy']:.2f}% "
        f"({em['Empty_Correct']}/{em['Empty_Gold']} | halluc={em['Empty_Hallucinated']} | F1={em['Empty_Rejection_F1']:.2f}%)"
    )
    print(
        f"  • Alignment / Truncation : unaligned={al['Unaligned_Predicted_Triplets']} | "
        f"empty_content_w_reasoning={al['Empty_Content_With_Reasoning']}"
    )
    print("=" * 75 + "\n", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate LLMs on ASTE SemEval V2 / aste_v3_format Test Split")
    parser.add_argument(
        "--model",
        type=str,
        choices=["gemma", "qwen", "all"],
        default="all",
        help="Which LLM to benchmark ('gemma', 'qwen', or 'all')",
    )
    parser.add_argument("--test_file", type=str, default=DEFAULT_ASTE_V3_TEST_FILE)
    parser.add_argument("--workers", type=int, default=8, help="Number of concurrent API workers")
    parser.add_argument("--force", action="store_true", help="Force re-evaluation and overwrite cache")
    parser.add_argument("--limit", type=int, default=0, help="Evaluate only first N samples (0 = all)")
    parser.add_argument("--tag", type=str, default="aste_v3", help="Filename suffix tag (default: aste_v3)")
    args = parser.parse_args()

    if args.model in ("gemma", "all"):
        run_llm_benchmark("gemma", test_file=args.test_file, workers=args.workers, force=args.force, limit=args.limit, tag=args.tag)
    if args.model in ("qwen", "all"):
        run_llm_benchmark("qwen", test_file=args.test_file, workers=args.workers, force=args.force, limit=args.limit, tag=args.tag)
