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
import threading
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
    _norm_char_seq,
    align_text_triplets_to_indices,
    compute_empty_sample_metrics,
    compute_semeval_v2_metrics,
    load_semeval_v2_items,
    resolve_predictions_jsonl_path,
    resolve_semeval_txt_path,
    resolve_test_file,
    save_predictions_jsonl,
    save_semeval_v2_predictions_txt,
)

DEFAULT_FEW_SHOT_SOURCE = os.path.join(
    PROJECT_ROOT, "data", "processed", "aste_frozen_real_only", "train_triplets.txt"
)

CURATED_FEW_SHOT_SENTENCES = [
    # 1. NEG (specific road)
    "Không chỉ xe máy , ô tô khi vượt qua đoạn ngập trên đường Lã Xuân Oai cũng bị chết máy .",
    # 2. POS (infrastructure recovery)
    "Hầm chui nút giao An Phú hết ngập , xe bắt đầu chạy qua 👇",
    # 3. NEU (neutral inquiry / uncertainty)
    "mng cho mình hỏi ở Trần Xuân Soạn có đang ngập không vậy ạ .",
    # 4. MULTI-TRIPLET (multi-road split)
    "Điểm ngập nặng nhất kể đến là khu vực giao lộ Phú Thuận - Huỳnh Tấn Phát . Nơi đây nước sâu , nhiều xe đi lại .",
    # 5. EMPTY [] (out-of-scope / non-flood meme)
    "Tại TP. Hồ Chí Minh , Hai diễn viên chính trong tuần này là Ngập Dâu Sữa Rang và Mộng Nho nha cả nhà",
]

API_KEY = os.environ.get("UIT_LLM_API_KEY", "").strip()

LLM_CONFIGS = {
    "gemma": {
        "display_name": "Gemma-4-26B",
        "model_id": "gemma-4-26b",
        "url": "https://llm.uit.edu.vn/gemma/v1/chat/completions",
        "api_key_env": "UIT_LLM_API_KEY",
        "verify_ssl": False,
        "max_tokens": 512,
        "temperature": 0.0,
        "output_dir": os.path.join(PROJECT_ROOT, "AI", "llm", "gemma_26b"),
        "timeout": 45,
    },
    "qwen": {
        "display_name": "Qwen3.8-27B",
        "model_id": "qwen3.8-27b",
        "url": "https://llm.uit.edu.vn/qwen/v1/chat/completions",
        "api_key_env": "UIT_LLM_API_KEY",
        "verify_ssl": False,
        "max_tokens": 2048,
        "temperature": 0.0,
        "output_dir": os.path.join(PROJECT_ROOT, "AI", "llm", "qwen_27b"),
        "timeout": 120,
    },
    "qwen4_fpt": {
        "display_name": "Qwen4-35B-A3B",
        "model_id": "Qwen4-35B-A3B",
        "url": "https://token-api.fpt.ai/v1/chat/completions",
        "api_key_env": "FPT_LLM_API_KEY",
        "verify_ssl": True,
        "rpm": 9.2,
        "max_retries": 8,
        "max_tokens": 2048,
        "temperature": 0.0,
        "output_dir": os.path.join(PROJECT_ROOT, "AI", "llm", "qwen4_35b_a3b"),
        "timeout": 120,
    },
    "kimi": {
        "display_name": "Kimi-K3.1-Pro",
        "model_id": "moonshotai/kimi-k3.1-pro",
        "url": "https://integrate.api.nvidia.com/v1/chat/completions",
        "api_key_env": "NVIDIA_LLM_API_KEY",
        "verify_ssl": True,
        "rpm": 35.0,
        "max_retries": 8,
        "max_tokens": 2048,
        "temperature": 0.0,
        "extra_payload": {"reasoning_effort": "low", "seed": 42},
        "output_dir": os.path.join(PROJECT_ROOT, "AI", "llm", "kimi_k31_pro"),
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


def select_few_shot_examples(
    k: int,
    source_path: str = DEFAULT_FEW_SHOT_SOURCE,
    forbidden_sentences: Optional[set] = None,
) -> List[Dict[str, Any]]:
    """Deterministically select K representative few-shot examples from `aste_frozen_real_only/train_triplets.txt`.

    Covers NEG, POS, NEU, multi-triplet, and empty `[]` for K=5 while guaranteeing
    zero overlap with evaluation sentences.
    """
    if k <= 0:
        return []
    items = load_semeval_v2_items(source_path)
    forbidden = forbidden_sentences or set()

    def _item_to_example(item: Dict[str, Any]) -> Dict[str, Any]:
        toks = item["tokens"]
        json_triplets = [
            {
                "aspect": " ".join(toks[i] for i in a),
                "opinion": " ".join(toks[i] for i in o),
                "polarity": p.upper(),
            }
            for a, o, p in item["semeval_triplets"]
        ]
        return {
            "id": item["id"],
            "sentence": item["sentence"],
            "assistant_json": json.dumps(json_triplets, ensure_ascii=False),
            "triplets": json_triplets,
        }

    by_sent = {it["sentence"]: it for it in items if it["sentence"] not in forbidden}
    selected: List[Dict[str, Any]] = []
    used_sents = set()

    for sent in CURATED_FEW_SHOT_SENTENCES:
        if len(selected) >= k:
            break
        if sent in by_sent and sent not in used_sents:
            selected.append(_item_to_example(by_sent[sent]))
            used_sents.add(sent)

    if len(selected) < k:
        # Deterministic category fallback if a non-default source file or K > 5 is used
        buckets: Dict[str, List[Dict[str, Any]]] = {"NEG": [], "POS": [], "NEU": [], "MULTI": [], "EMPTY": []}
        for it in items:
            sent = it["sentence"]
            if sent in forbidden or sent in used_sents:
                continue
            toks = it["tokens"]
            if len(toks) > 45:
                continue
            trips = it["semeval_triplets"]
            if len(trips) == 0:
                buckets["EMPTY"].append(it)
            elif len(trips) >= 2:
                buckets["MULTI"].append(it)
            else:
                pol = trips[0][2].upper()
                if pol in buckets:
                    buckets[pol].append(it)
        order = ("NEG", "POS", "NEU", "MULTI", "EMPTY")
        idx = 0
        while len(selected) < k:
            added = False
            for cat in order:
                if idx < len(buckets[cat]) and len(selected) < k:
                    it = buckets[cat][idx]
                    if it["sentence"] not in used_sents:
                        selected.append(_item_to_example(it))
                        used_sents.add(it["sentence"])
                        added = True
            if not added:
                break
            idx += 1

    if len(selected) < k:
        for it in items:
            if len(selected) >= k:
                break
            if it["sentence"] not in forbidden and it["sentence"] not in used_sents:
                selected.append(_item_to_example(it))
                used_sents.add(it["sentence"])

    return selected[:k]


# ---------------------------------------------------------------------------
# EVALUATION (SEMEVAL V2 INDEX METRICS + TEXT-LEVEL DIAGNOSTICS)
# ---------------------------------------------------------------------------
def _prf(gold: int, pred: int, correct: int) -> Tuple[float, float, float]:
    p = (correct / pred * 100.0) if pred > 0 else 0.0
    r = (correct / gold * 100.0) if gold > 0 else 0.0
    f = (2.0 * p * r / (p + r)) if (p + r) > 0 else 0.0
    return round(p, 2), round(r, 2), round(f, 2)


def evaluate_aste_v3(
    gold_items: List[Dict[str, Any]],
    predictions: List[Dict[str, Any]],
    return_aligned: bool = False,
):
    pred_map = {p["id"]: p for p in predictions}

    all_gold_idx = []
    all_pred_idx = []
    extra_per_item = []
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
        extra_per_item.append({
            "raw_output": pred_entry.get("raw_response", ""),
            "unaligned_count": unal,
            "http_status": pred_entry.get("http_status", 0),
        })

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
    if return_aligned:
        return metrics, all_gold_idx, all_pred_idx, extra_per_item
    return metrics


# ---------------------------------------------------------------------------
# API WORKER
# ---------------------------------------------------------------------------
def build_llm_messages(
    cfg: Dict[str, Any],
    text: str,
    few_shot_examples: Optional[List[Dict[str, Any]]] = None,
) -> List[Dict[str, str]]:
    prompt_to_use = ASTE_V3_SYSTEM_PROMPT
    if any(k in cfg["model_id"].lower() for k in ("qwen", "kimi")):
        prompt_to_use += (
            "\n\nLƯU Ý: Suy nghĩ cực kỳ ngắn gọn (tối đa 1–2 câu ngắn) "
            "rồi xuất ngay mảng JSON kết quả."
        )

    messages: List[Dict[str, str]] = [{"role": "system", "content": prompt_to_use}]
    for ex in few_shot_examples or []:
        messages.append({"role": "user", "content": ex["sentence"]})
        messages.append({"role": "assistant", "content": ex["assistant_json"]})
    messages.append({"role": "user", "content": text})
    return messages


class _RateLimiter:
    """Thread-safe minimum-interval rate limiter (requests per minute)."""

    def __init__(self, rpm: float) -> None:
        self.min_interval = 60.0 / rpm if rpm and rpm > 0 else 0.0
        self._lock = threading.Lock()
        self._next_allowed = 0.0

    def wait(self) -> None:
        if self.min_interval <= 0:
            return
        with self._lock:
            now = time.monotonic()
            wait_sec = self._next_allowed - now
            if wait_sec > 0:
                self._next_allowed += self.min_interval
            else:
                self._next_allowed = now + self.min_interval
                wait_sec = 0.0
        if wait_sec > 0:
            time.sleep(wait_sec)


def call_llm_single(
    cfg: Dict[str, Any],
    item: Dict[str, Any],
    max_retries: int = 3,
    few_shot_examples: Optional[List[Dict[str, Any]]] = None,
    rate_limiter: Optional[_RateLimiter] = None,
) -> Dict[str, Any]:
    api_key_env = cfg.get("api_key_env", "UIT_LLM_API_KEY")
    api_key = os.environ.get(api_key_env, "").strip() or (API_KEY if api_key_env == "UIT_LLM_API_KEY" else "")
    if not api_key:
        raise ValueError(f"Missing {api_key_env} environment variable (set it in .env or shell).")
    text = item["sentence"]
    item_id = item["id"]
    effective_retries = max(max_retries, int(cfg.get("max_retries", max_retries)))

    payload = {
        "model": cfg["model_id"],
        "messages": build_llm_messages(cfg, text, few_shot_examples),
        "temperature": cfg["temperature"],
        "max_tokens": cfg["max_tokens"],
    }
    if cfg.get("extra_payload"):
        payload.update(cfg["extra_payload"])

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    raw_response = ""
    reasoning_text = ""
    duration = 0.0
    http_status = 0

    for attempt in range(effective_retries):
        if rate_limiter is not None:
            rate_limiter.wait()
        t0 = time.time()
        try:
            resp = requests.post(
                cfg["url"],
                json=payload,
                headers=headers,
                verify=cfg.get("verify_ssl", False),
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
            if resp.status_code == 429:
                retry_after = resp.headers.get("Retry-After") or resp.headers.get("retry-after")
                try:
                    sleep_sec = float(retry_after) + 2.0 if retry_after else min(65.0, 10.0 * (attempt + 1))
                except ValueError:
                    sleep_sec = min(65.0, 10.0 * (attempt + 1))
                time.sleep(sleep_sec)
            else:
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
    few_shot: int = 0,
    few_shot_source: str = DEFAULT_FEW_SHOT_SOURCE,
    save_predictions: Optional[str] = "AUTO",
    output_report: Optional[str] = None,
    save_semeval_txt: Optional[str] = None,
    cache_file_override: Optional[str] = None,
    rpm: Optional[float] = None,
):
    cfg = LLM_CONFIGS[model_key]
    effective_rpm = rpm if rpm is not None else cfg.get("rpm")
    rate_limiter = _RateLimiter(effective_rpm) if effective_rpm else None
    resolved_test = resolve_test_file(test_file)
    test_items = load_semeval_v2_items(resolved_test)
    if limit > 0:
        test_items = test_items[:limit]

    test_sents = {it["sentence"] for it in test_items}
    few_shot_examples = (
        select_few_shot_examples(few_shot, few_shot_source, forbidden_sentences=test_sents)
        if few_shot > 0
        else []
    )

    print("=" * 80)
    print(f"🚀 BẮT ĐẦU BENCHMARK LLM: {cfg['display_name']} ({cfg['model_id']})")
    print(f"  • Endpoint URL : {cfg['url']}")
    print(f"  • Test Dataset : {resolved_test} ({len(test_items)} samples)")
    print(f"  • Prompt Mode  : {len(few_shot_examples)}-shot" + (f" (from {os.path.basename(few_shot_source)})" if few_shot_examples else " (zero-shot)"))
    rpm_info = f" | Rate Limit: {effective_rpm} RPM" if effective_rpm else ""
    print(f"  • Max Tokens   : {cfg['max_tokens']} | Concurrency: {workers} workers{rpm_info}")
    print(f"  • Force Re-run : {force} | Tag: {tag}")
    print("=" * 80, flush=True)

    report_dir = os.path.join(cfg["output_dir"], "test", "benchmark_reports")
    pred_dir = os.path.join(cfg["output_dir"], "test")
    os.makedirs(report_dir, exist_ok=True)
    os.makedirs(pred_dir, exist_ok=True)

    effective_tag = tag
    if few_shot > 0 and f"fs{few_shot}" not in effective_tag:
        effective_tag = f"{effective_tag}_fs{few_shot}" if effective_tag else f"fs{few_shot}"
    suffix = f"_{effective_tag}" if effective_tag else ""
    cache_file = cache_file_override or os.path.join(pred_dir, f"predictions{suffix}.json")
    predictions: List[Dict[str, Any]] = []
    cached_ids = set()

    if force and os.path.exists(cache_file):
        print(f"[*] Force re-run: removing old cache {cache_file}", flush=True)
        os.remove(cache_file)
    elif os.path.exists(cache_file):
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                loaded_preds = json.load(f)
            # Only keep valid HTTP 200 responses in cache; failed (e.g., 429) items will be retried
            predictions = [p for p in loaded_preds if p.get("http_status", 200) == 200]
            dropped = len(loaded_preds) - len(predictions)
            cached_ids = {p["id"] for p in predictions}
            msg = f"[i] Loaded {len(cached_ids)} valid cached predictions from {cache_file}"
            if dropped:
                msg += f" (dropped {dropped} non-200 entries for retry)"
            print(msg, flush=True)
        except Exception:
            predictions = []

    remaining_items = [item for item in test_items if item["id"] not in cached_ids]
    print(f"[*] Remaining to query: {len(remaining_items)} / {len(test_items)}", flush=True)

    t_start = time.time()
    if remaining_items:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
            future_to_item = {
                executor.submit(call_llm_single, cfg, item, 3, few_shot_examples, rate_limiter): item
                for item in remaining_items
            }
            done_count = 0
            non_200_count = 0
            for future in concurrent.futures.as_completed(future_to_item):
                res = future.result()
                if res.get("http_status") != 200:
                    non_200_count += 1
                predictions.append(res)
                done_count += 1
                if done_count % 25 == 0 or done_count == len(remaining_items):
                    elapsed = time.time() - t_start
                    speed = done_count / elapsed if elapsed > 0 else 0.0
                    print(
                        f"  • [{cfg['display_name']}] Progress: {done_count}/{len(remaining_items)} "
                        f"({done_count/len(remaining_items)*100:.1f}%) | {speed:.2f} samples/s | non_200={non_200_count}",
                        flush=True,
                    )
                    with open(cache_file, "w", encoding="utf-8") as f:
                        json.dump(predictions, f, indent=2, ensure_ascii=False)

    total_eval_time = round(time.time() - t_start, 2)
    with open(cache_file, "w", encoding="utf-8") as f:
        json.dump(predictions, f, indent=2, ensure_ascii=False)
    print(f"[+] Saved {len(predictions)} predictions -> {cache_file}", flush=True)

    metrics, all_gold_idx, all_pred_idx, extra_per_item = evaluate_aste_v3(
        test_items, predictions, return_aligned=True
    )
    metrics["model_name"] = cfg["display_name"]
    metrics["model_id"] = cfg["model_id"]
    metrics["format"] = "semeval_v2"
    metrics["seed"] = 42
    metrics["train_time"] = 0.0
    metrics["train_time_sec"] = 0.0
    metrics["few_shot"] = few_shot
    if few_shot > 0:
        metrics["few_shot_source"] = few_shot_source
        metrics["few_shot_ids"] = [ex["id"] for ex in few_shot_examples]
    metrics["test_file"] = resolved_test
    metrics["num_samples"] = len(test_items)
    metrics["Evaluation_Time_Seconds"] = total_eval_time
    metrics["Samples_Per_Second"] = (
        round(len(remaining_items) / total_eval_time, 2) if total_eval_time > 0 and remaining_items else 0.0
    )

    report_file = output_report or os.path.join(report_dir, f"test_report{suffix}.json")
    default_jsonl = (
        resolve_predictions_jsonl_path("AUTO", report_file)
        if output_report
        else os.path.join(pred_dir, f"predictions{suffix}.jsonl")
    )
    pred_jsonl_path = (
        default_jsonl
        if save_predictions == "AUTO"
        else resolve_predictions_jsonl_path(save_predictions, report_file, default_dir=pred_dir)
    )
    if pred_jsonl_path:
        for d in extra_per_item:
            d["model_name"] = cfg["model_id"]
            d["few_shot"] = few_shot
        save_predictions_jsonl(pred_jsonl_path, test_items, all_gold_idx, all_pred_idx, extra_per_item)
        metrics["predictions_file"] = pred_jsonl_path
        print(f"[+] Saved standardized JSONL -> {pred_jsonl_path}", flush=True)

    semeval_txt_path = resolve_semeval_txt_path(save_semeval_txt, report_file)
    if semeval_txt_path:
        save_semeval_v2_predictions_txt(semeval_txt_path, test_items, all_pred_idx)
        metrics["semeval_predictions_file"] = semeval_txt_path
        print(f"[+] Saved SemEval-V2 txt     -> {semeval_txt_path}", flush=True)

    os.makedirs(os.path.dirname(os.path.abspath(report_file)), exist_ok=True)
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    print(f"[+] Saved benchmark report -> {report_file}", flush=True)

    tm = metrics["Triplet_Strict_Match"]
    rel = metrics["Triplet_Relaxed_Overlap"]
    iou = metrics["Triplet_IoU_50"]
    am = metrics["Aspect_Span"]
    om = metrics["Opinion_Span"]
    em = metrics["Empty_Samples"]
    st = metrics["Surface_Text_Triplet_Match"]
    al = metrics["Alignment_Stats"]

    print("\n" + "=" * 75)
    print(f"📊 TEST REPORT: {cfg['display_name']} [{len(few_shot_examples)}-shot] on {os.path.basename(resolved_test)} ({len(test_items)} samples)")
    print("=" * 75)
    print(f"  • Triplet Strict (Index) : F1={tm['F1']:.2f}% | P={tm['Precision']:.2f}% | R={tm['Recall']:.2f}% [{tm['Correct']}/{tm['Gold']}]")
    print(f"  • Triplet Relaxed F1     : F1={rel['F1']:.2f}% | P={rel['Precision']:.2f}% | R={rel['Recall']:.2f}% [{rel['Correct']}/{rel['Gold']}]")
    print(f"  • Triplet IoU >= 0.50    : F1={iou['F1']:.2f}% | P={iou['Precision']:.2f}% | R={iou['Recall']:.2f}% [{iou['Correct']}/{iou['Gold']}]")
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
        choices=["gemma", "qwen", "qwen4_fpt", "kimi", "all"],
        default="all",
        help="Which LLM to benchmark ('gemma', 'qwen', 'qwen4_fpt', 'kimi', or 'all')",
    )
    parser.add_argument("--test_file", type=str, default=DEFAULT_ASTE_V3_TEST_FILE)
    parser.add_argument("--workers", type=int, default=8, help="Number of concurrent API workers")
    parser.add_argument("--rpm", type=float, default=None, help="Optional max requests per minute rate limit (overrides model default)")
    parser.add_argument("--force", action="store_true", help="Force re-evaluation and overwrite cache")
    parser.add_argument("--limit", type=int, default=0, help="Evaluate only first N samples (0 = all)")
    parser.add_argument("--tag", type=str, default="aste_v3", help="Filename suffix tag (default: aste_v3)")
    parser.add_argument("--few_shot", type=int, default=0, help="Number of in-context few-shot examples (e.g., 5)")
    parser.add_argument(
        "--few_shot_source",
        type=str,
        default=DEFAULT_FEW_SHOT_SOURCE,
        help="Training file used to draw few-shot examples (default: aste_frozen_real_only/train_triplets.txt)",
    )
    parser.add_argument(
        "--save_predictions",
        nargs="?",
        const="AUTO",
        default="AUTO",
        help="Output path for standardized predictions JSONL (defaults to predictions_<tag>.jsonl).",
    )
    parser.add_argument(
        "--output_report",
        type=str,
        default=None,
        help="Optional explicit output path for the benchmark report JSON.",
    )
    parser.add_argument(
        "--save_semeval_txt",
        nargs="?",
        const="AUTO",
        default=None,
        help="Optional output path for SemEval-V2 predictions .txt (or pass flag without value for AUTO).",
    )
    parser.add_argument(
        "--cache_file",
        type=str,
        default=None,
        help="Optional explicit raw-response cache JSON file to reuse or write.",
    )
    args = parser.parse_args()

    if args.model in ("gemma", "all"):
        run_llm_benchmark(
            "gemma",
            test_file=args.test_file,
            workers=args.workers,
            force=args.force,
            limit=args.limit,
            tag=args.tag,
            few_shot=args.few_shot,
            few_shot_source=args.few_shot_source,
            save_predictions=args.save_predictions,
            output_report=args.output_report,
            save_semeval_txt=args.save_semeval_txt,
            cache_file_override=args.cache_file,
            rpm=args.rpm,
        )
    if args.model in ("qwen", "all"):
        run_llm_benchmark(
            "qwen",
            test_file=args.test_file,
            workers=args.workers,
            force=args.force,
            limit=args.limit,
            tag=args.tag,
            few_shot=args.few_shot,
            few_shot_source=args.few_shot_source,
            save_predictions=args.save_predictions,
            output_report=args.output_report,
            save_semeval_txt=args.save_semeval_txt,
            cache_file_override=args.cache_file,
            rpm=args.rpm,
        )
    if args.model == "qwen4_fpt":
        run_llm_benchmark(
            "qwen4_fpt",
            test_file=args.test_file,
            workers=args.workers,
            force=args.force,
            limit=args.limit,
            tag=args.tag,
            few_shot=args.few_shot,
            few_shot_source=args.few_shot_source,
            save_predictions=args.save_predictions,
            output_report=args.output_report,
            save_semeval_txt=args.save_semeval_txt,
            cache_file_override=args.cache_file,
            rpm=args.rpm,
        )
    if args.model == "kimi":
        run_llm_benchmark(
            "kimi",
            test_file=args.test_file,
            workers=args.workers,
            force=args.force,
            limit=args.limit,
            tag=args.tag,
            few_shot=args.few_shot,
            few_shot_source=args.few_shot_source,
            save_predictions=args.save_predictions,
            output_report=args.output_report,
            save_semeval_txt=args.save_semeval_txt,
            cache_file_override=args.cache_file,
            rpm=args.rpm,
        )
