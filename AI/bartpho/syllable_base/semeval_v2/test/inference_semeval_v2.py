"""
AI/bartpho/syllable_base/test/inference.py
--------------------------------------------------------------------------------
Inference Module for fine-tuned BARTpho-syllable-base Generative ASTE Model.
Transforms raw input texts into structured Aspect-Sentiment-Opinion Triplets:
[{'aspect': '...', 'opinion': '...', 'polarity': 'POS|NEG|NEU'}]

Supports both SemEval v2 index format and linearized word format.
"""

import os
import sys
import json
import re
import ast
import unicodedata
from typing import List, Dict, Any, Optional, Tuple

import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SEMEVAL_DIR = os.path.dirname(SCRIPT_DIR)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(SEMEVAL_DIR))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from AI.adapters.semeval_v2_loader import parse_semeval_v2_string as _shared_parse_semeval_v2

DEFAULT_CHECKPOINT_DIR = os.path.join(SEMEVAL_DIR, "finetune", "checkpoints", "best_aste_model")


def parse_semeval_v2_string(text: str) -> List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]:
    """Delegate SemEval V2 bracketed or pipe-delimited parsing to shared adapter."""
    return _shared_parse_semeval_v2(text)


def parse_triplets_from_string(text: str) -> List[Dict[str, str]]:
    """Parses linearized target text into structured triplets."""
    if not text or text.strip().lower() in ["none", ""]:
        return []

    triplets = []
    raw_items = [x.strip() for x in text.split(";") if x.strip()]
    if not raw_items:
        raw_items = re.findall(r'\((.*?)\)', text)

    seen = set()
    for raw_item in raw_items:
        clean_item = raw_item.strip()
        if clean_item.startswith("(") and clean_item.endswith(")"):
            clean_item = clean_item[1:-1].strip()

        parts = [p.strip() for p in clean_item.split("|")]
        if len(parts) >= 3:
            asp = unicodedata.normalize('NFC', parts[0]).strip()
            opi = unicodedata.normalize('NFC', parts[1]).strip()
            pol = parts[2].strip().upper()
            if pol not in ["POS", "NEG", "NEU"]:
                pol = "NEG"
            key = (asp.lower(), opi.lower(), pol)
            if asp and opi and key not in seen:
                seen.add(key)
                triplets.append({
                    "aspect": asp,
                    "opinion": opi,
                    "polarity": pol
                })
        elif len(parts) == 2:
            asp = unicodedata.normalize('NFC', parts[0]).strip()
            opi = unicodedata.normalize('NFC', parts[1]).strip()
            key = (asp.lower(), opi.lower(), "NEG")
            if asp and opi and key not in seen:
                seen.add(key)
                triplets.append({
                    "aspect": asp,
                    "opinion": opi,
                    "polarity": "NEG"
                })

    return triplets


class ASTEPredictor:
    """Predictor class wrapping fine-tuned BARTpho-syllable-base ASTE Seq2Seq model."""
    def __init__(self, checkpoint_dir: str = DEFAULT_CHECKPOINT_DIR, device: Optional[str] = None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        print(f"[*] Đang tải checkpoint BARTpho Syllable ASTE từ: {checkpoint_dir} (Thiết bị: {self.device})...")

        if not os.path.exists(checkpoint_dir):
            raise FileNotFoundError(f"Checkpoint không tồn tại tại: {checkpoint_dir}")

        self.tokenizer = AutoTokenizer.from_pretrained(checkpoint_dir)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(checkpoint_dir)
        self.model.to(self.device)
        self.model.eval()
        print("[+] Nạp mô hình BARTpho Syllable ASTE thành công!")

    def predict(self, text: str, max_length: int = 160, num_beams: int = 4, no_repeat_ngram_size: int = 3) -> Dict[str, Any]:
        if not text or len(text.strip()) == 0:
            return {"input_text": "", "raw_output": "[]", "triplets": [], "semeval_triplets": []}

        clean_input = unicodedata.normalize('NFC', text).strip()
        inputs = self.tokenizer(
            clean_input,
            return_tensors="pt",
            max_length=256,
            truncation=True
        )
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_length=max_length,
                num_beams=num_beams,
                early_stopping=(num_beams > 1),
                use_cache=True,
                no_repeat_ngram_size=no_repeat_ngram_size
            )

        raw_str = self.tokenizer.decode(outputs[0], skip_special_tokens=True).strip()

        # Check if output is SemEval v2 index format: `( 0 1 | 4 | POS )` or `[([0, 1], [4], 'POS')]`
        semeval_triplets = parse_semeval_v2_string(raw_str)
        if semeval_triplets:
            idx_triplets = semeval_triplets
            tokens = clean_input.split()
            triplets = []
            seen = set()
            for a_idx, o_idx, pol in idx_triplets:
                asp_toks = [tokens[i] for i in a_idx if i < len(tokens)]
                opn_toks = [tokens[i] for i in o_idx if i < len(tokens)]
                asp = " ".join(asp_toks).strip()
                opn = " ".join(opn_toks).strip()
                if asp and opn:
                    key = (asp.lower(), opn.lower(), pol.upper())
                    if key not in seen:
                        seen.add(key)
                        triplets.append({"aspect": asp, "opinion": opn, "polarity": pol.upper()})
        else:
            triplets = parse_triplets_from_string(raw_str)

        return {
            "input_text": clean_input,
            "raw_output": raw_str,
            "triplets": triplets,
            "semeval_triplets": semeval_triplets
        }


def main():
    test_cases = [
        "Đường Võ Văn Ngân nước chảy như thác đổ , nhiều xe máy chết máy dắt bộ bì bõm .",
        "Mưa lớn khiến đường Nguyễn Hữu Cảnh ngập sâu lút nửa bánh xe , giao thông tê liệt .",
        "Đến chiều tối nước đã rút hết trên đường Tân Kỳ Tân Quý , xe cộ đi lại thông thoáng .",
        "Hôm nay trời nắng đẹp , không có mưa ngập ở quận 1 ."
    ]

    predictor = ASTEPredictor()
    for tc in test_cases:
        res = predictor.predict(tc)
        print("\nInput      :", res["input_text"])
        print("Raw Output :", res["raw_output"])
        print("Triplets   :", res["triplets"])


if __name__ == "__main__":
    main()
