# -*- coding: utf-8 -*-
"""
bigdata/ai_service/ai_microservice.py
--------------------------------------------------------------------------------
RadiNet Multimodal AI Microservice (Port 8001) - v2.0
Implements the 2-Branch AI Architecture defined in ARCHITECTURE_V2_AND_AI_IMPLEMENTATION_GUIDE.md:

1. Branch 1 (Fast Path):
   - Model: vinai/phobert-base-v2 (Span / Table-filling ASTE)
   - Input: Text (Title, Caption, Post content)
   - Latency: <= 10ms on GPU (strict SLA <= 35ms)
   - Zero hallucination, extracts verbatim spans for GIS Grounding

2. Branch 2 (Slow Path):
   - Models: CLIP ViT-B/32 (Vision) + PhoWhisper-base (Audio ASR) + BARTpho-syllable (Generative ASTE)
   - Input: Video URL / Media attachments + Caption
   - Latency: ~1.5s - 5.0s (SLA <= 10.0s)
   - Verifies visual flood scene, transcribes spoken speech, fuses cross-modal features

3. Unified Endpoint:
   - POST /api/v1/predict-multimodal: Auto-routes to Fast Path or Slow Path based on media presence
   - Maintains 100% backward compatibility with pipeline/veracity_checker.py
"""

import os
import sys
import warnings
warnings.filterwarnings('ignore', category=UserWarning, module='transformers')
from transformers import logging as tf_logging
tf_logging.set_verbosity_error()
import io
import time
import wave
import argparse
import threading
import unicodedata
from typing import Dict, Any, List, Optional
from contextlib import asynccontextmanager

import numpy as np
from PIL import Image
import torch
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

# Setup Project Path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from pipeline.incident_score import incident_score
from pipeline.multimodal_streamer import stream_thumbnail_in_memory, stream_audio_in_memory

PORT = int(os.environ.get("AI_SERVICE_PORT", 8001))
DEVICE_STR = os.environ.get("AI_SERVICE_DEVICE") or ("cuda:0" if torch.cuda.is_available() else "cpu")
DEVICE = torch.device(DEVICE_STR)
_MODEL_LOCK = threading.Lock()
_FAST_PATH_LOCK = threading.Lock()
_SLOW_PATH_LOCK = threading.Lock()
_MEDIA_CAPACITY = threading.BoundedSemaphore(2)

# Global Model Registry
MODELS = {
    "phobert_fast": None,
    "clip_model": None,
    "clip_processor": None,
    "whisper_model": None,
    "whisper_processor": None,
    "bartpho_predictor": None,
    "device": DEVICE_STR,
    "is_ready": False
}

CLIP_CANDIDATE_LABELS = [
    "a flooded street in a city with deep standing water and submerged vehicles",
    "a normal dry city road with clear traffic",
    "an indoor room, food dish, or personal selfie"
]


# =============================================================================
# MODEL INITIALIZATION & WARMING
# =============================================================================
def load_all_models():
    """Loads all AI models into GPU memory in FP16 to minimize VRAM footprint."""
    print(f"\n[*] Initializing RadiNet AI Models on device: {DEVICE_STR}...")
    t0 = time.time()

    ha = {}
    if not (os.getenv("AI_PHOBERT_CHECKPOINT_DIR") or os.getenv("AI_BARTPHO_CHECKPOINT_DIR")):
        try:
            from scripts.benchmarks.install_ha1 import active_pair
            ha = active_pair()
        except Exception as exc:
            print(f"HA1 verification failed, using previous defaults: {exc}")
    MODELS["ha1_revision"] = None
    MODELS["phobert_fast"] = MODELS["bartpho_predictor"] = None
    # 1. Fast Path: PhoBERT-base-v2 ASTE (semeval_v2 checkpoint first, legacy fallback)
    try:
        semeval_phobert_ckpt = os.environ.get("AI_PHOBERT_CHECKPOINT_DIR") or ha.get("phobert") or os.path.join(
            ROOT_DIR, "AI", "phobert", "base_v2", "semeval_v2", "finetune", "checkpoints", "best_model"
        )
        legacy_phobert_ckpt = os.path.join(ROOT_DIR, "AI", "phobert", "base_v2", "finetune", "checkpoints")
        if os.path.exists(os.path.join(semeval_phobert_ckpt, "phobert_aste_weights.pt")):
            from bigdata.ai_service.semeval_v2_adapter import PhoBertSemEvalASTEPredictor

            MODELS["phobert_fast"] = PhoBertSemEvalASTEPredictor(
                checkpoint_dir=semeval_phobert_ckpt, device=DEVICE_STR
            )
            print("    [+] Branch 1 (Fast Path): PhoBERT-base-v2 (semeval_v2) loaded successfully.")
        elif os.path.exists(os.path.join(legacy_phobert_ckpt, "best_phobert_aste.pt")):
            from scripts.training.train_phobert_aste import PhoBertASTEPredictor

            MODELS["phobert_fast"] = PhoBertASTEPredictor(checkpoint_dir=legacy_phobert_ckpt, device=DEVICE_STR)
            print("    [+] Branch 1 (Fast Path): PhoBERT-base-v2 loaded successfully.")
    except Exception as e:
        print(f"    [-] Warning: Could not load PhoBERT Fast Path: {e}")

    # 2. Slow Path: CLIP ViT-B/32
    try:
        from transformers import CLIPProcessor, CLIPModel
        try:
            clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32", local_files_only=True)
            MODELS["clip_processor"] = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32", local_files_only=True)
        except Exception:
            clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
            MODELS["clip_processor"] = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
        if DEVICE.type == "cuda":
            clip_model = clip_model.half()
        MODELS["clip_model"] = clip_model.to(DEVICE)
        MODELS["clip_model"].eval()
        precision_tag = "FP16" if DEVICE.type == "cuda" else "FP32"
        print(f"    [+] Branch 2 (Vision): CLIP ViT-B/32 ({precision_tag}) loaded successfully.")
    except Exception as e:
        print(f"    [-] Warning: Could not load CLIP Vision model: {e}")

    # 3. Slow Path: PhoWhisper-base ASR
    try:
        from transformers import WhisperProcessor, WhisperForConditionalGeneration
        try:
            whisper_model = WhisperForConditionalGeneration.from_pretrained("vinai/phowhisper-base", local_files_only=True)
            MODELS["whisper_processor"] = WhisperProcessor.from_pretrained("vinai/phowhisper-base", local_files_only=True)
        except Exception:
            whisper_model = WhisperForConditionalGeneration.from_pretrained("vinai/phowhisper-base")
            MODELS["whisper_processor"] = WhisperProcessor.from_pretrained("vinai/phowhisper-base")
        if DEVICE.type == "cuda":
            whisper_model = whisper_model.half()
        MODELS["whisper_model"] = whisper_model.to(DEVICE)
        MODELS["whisper_model"].eval()
        precision_tag = "FP16" if DEVICE.type == "cuda" else "FP32"
        print(f"    [+] Branch 2 (Audio): PhoWhisper-base ASR ({precision_tag}) loaded successfully.")
    except Exception as e:
        print(f"    [-] Warning: Could not load PhoWhisper model: {e}")

    # 4. Slow Path: BARTpho-syllable Generative ASTE (semeval_v2 checkpoint first, legacy fallback)
    def _has_hf_weights(ckpt_dir: str) -> bool:
        return any(
            os.path.exists(os.path.join(ckpt_dir, fname))
            for fname in ("model.safetensors", "pytorch_model.bin")
        )

    try:
        semeval_bart_ckpt = os.environ.get("AI_BARTPHO_CHECKPOINT_DIR") or ha.get("bartpho") or os.path.join(
            ROOT_DIR, "AI", "bartpho", "syllable_base", "semeval_v2", "finetune", "checkpoints", "best_aste_model"
        )
        legacy_bart_ckpt = os.path.join(ROOT_DIR, "AI", "bartpho", "syllable_base", "finetune", "checkpoints", "best_aste_model")
        if _has_hf_weights(semeval_bart_ckpt):
            from bigdata.ai_service.semeval_v2_adapter import BartphoSemEvalAdapter

            pred = BartphoSemEvalAdapter(
                checkpoint_dir=semeval_bart_ckpt,
                device=DEVICE_STR,
                use_fp16=(DEVICE.type == "cuda"),
            )
            MODELS["bartpho_predictor"] = pred
            precision_tag = "FP16" if DEVICE.type == "cuda" else "FP32"
            print(f"    [+] Branch 2 (ASTE Fusion): BARTpho-syllable semeval_v2 ({precision_tag}) loaded successfully.")
        elif _has_hf_weights(legacy_bart_ckpt):
            from AI.bartpho.test.inference import ASTEPredictor

            pred = ASTEPredictor(checkpoint_dir=legacy_bart_ckpt, device=DEVICE_STR)
            if DEVICE.type == "cuda":
                pred.model = pred.model.half()
            MODELS["bartpho_predictor"] = pred
            precision_tag = "FP16" if DEVICE.type == "cuda" else "FP32"
            print(f"    [+] Branch 2 (ASTE Fusion): BARTpho-syllable ({precision_tag}) loaded successfully.")
    except Exception as e:
        print(f"    [-] Warning: Could not load BARTpho model: {e}")

    if ha and MODELS["phobert_fast"] and MODELS["bartpho_predictor"]:
        MODELS["ha1_revision"] = ha["revision"]
    MODELS["is_ready"] = True
    vram_mb = torch.cuda.memory_allocated(DEVICE) / (1024 * 1024) if torch.cuda.is_available() else 0
    print(f"[*] All models initialized in {time.time() - t0:.2f}s! VRAM allocated: {vram_mb:.1f} MB\n")


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_all_models()
    yield
    print("[*] Shutting down AI Microservice.")


# =============================================================================
# FASTAPI APP & SCHEMAS
# =============================================================================
app = FastAPI(
    title="RadiNet Multimodal Flood AI Microservice",
    version="2.0",
    description="Dual-branch AI Service: Fast Path (PhoBERT ASTE) & Slow Path (CLIP + PhoWhisper + BARTpho)",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class FastPredictionRequest(BaseModel):
    post_id: Optional[str] = "post_raw"
    text: str = Field(..., description="Sentence or post caption text to extract triplets from")


class SlowPredictionRequest(BaseModel):
    post_id: Optional[str] = "post_raw"
    text: Optional[str] = ""
    media_urls: Optional[List[str]] = []
    video_url: Optional[str] = None


class UnifiedPredictionRequest(BaseModel):
    post_id: Optional[str] = "post_raw"
    text: Optional[str] = ""
    media_urls: Optional[List[str]] = []
    video_url: Optional[str] = None


# =============================================================================
# CORE PREDICTION LOGIC
# =============================================================================
def execute_fast_path(text: str) -> List[Dict[str, Any]]:
    """Runs PhoBERT Fast Path (<=10ms). Falls back to heuristic if model not loaded."""
    if not text:
        return []

    phobert = MODELS.get("phobert_fast")
    if phobert is not None:
        try:
            with _FAST_PATH_LOCK, torch.inference_mode():
                return phobert.predict(text)
        except Exception as e:
            print(f"[FastPath] PhoBERT error: {e}")

    # Graceful fallback heuristic if PhoBERT is unavailable
    text_lower = text.lower()
    if any(k in text_lower for k in ["ngập", "lụt", "chết máy", "nước dâng", "triều cường"]):
        return [{
            "aspect": "Điểm ngập đô thị",
            "opinion": "ngập sâu",
            "polarity": "NEG",
            "confidence": 0.75
        }]
    return []


def execute_slow_path(text: str, video_url: Optional[str]) -> Dict[str, Any]:
    """Cap concurrent downloads and inference even if a client disconnects."""
    if not _MEDIA_CAPACITY.acquire(blocking=False):
        raise HTTPException(status_code=503, detail="media_capacity")
    try:
        return _run_media(text, video_url)
    finally:
        _MEDIA_CAPACITY.release()


def _run_media(text, video_url):
    visual_result = {"checked": False, "is_flood": False, "confidence": 0.50, "water_level_detected": "normal"}
    audio_transcript = ""
    triplets = []

    # 1. Vision Verification via CLIP
    if video_url and MODELS.get("clip_model") is not None:
        try:
            thumb_bytes = stream_thumbnail_in_memory(video_url)
            if thumb_bytes:
                img = Image.open(io.BytesIO(thumb_bytes)).convert("RGB")
                inputs = MODELS["clip_processor"](
                    text=CLIP_CANDIDATE_LABELS,
                    images=img,
                    return_tensors="pt",
                    padding=True
                ).to(DEVICE)
                with _SLOW_PATH_LOCK, torch.inference_mode():
                    outputs = MODELS["clip_model"](**inputs)
                    probs = outputs.logits_per_image.softmax(dim=1).squeeze().tolist()
                
                flood_prob = probs[0]
                visual_result = {
                    "checked": True,
                    "is_flood": bool(flood_prob >= 0.50),
                    "confidence": round(float(flood_prob), 2),
                    "water_level_detected": "deep" if flood_prob >= 0.85 else "shallow"
                }
        except Exception as e:
            print(f"[SlowPath] CLIP Vision error: {e}")

    # 2. Speech-to-Text via PhoWhisper
    if video_url and MODELS.get("whisper_model") is not None:
        try:
            audio_bytes = stream_audio_in_memory(video_url)
            if audio_bytes and len(audio_bytes) > 2048:
                with wave.open(io.BytesIO(audio_bytes), "rb") as wf:
                    n_frames = min(wf.getnframes(), 16000 * 30) # 30s limit
                    raw_audio = np.frombuffer(wf.readframes(n_frames), dtype=np.int16).astype(np.float32) / 32768.0

                inputs = MODELS["whisper_processor"](raw_audio, sampling_rate=16000, return_tensors="pt")
                feat = inputs.input_features.to(device=DEVICE, dtype=MODELS["whisper_model"].dtype)
                with _SLOW_PATH_LOCK, torch.inference_mode():
                    pred_ids = MODELS["whisper_model"].generate(feat, language="vi", task="transcribe")
                audio_transcript = MODELS["whisper_processor"].batch_decode(pred_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)[0].strip()
        except Exception as e:
            print(f"[SlowPath] PhoWhisper ASR error: {e}")

    # 3. Triplet ASTE Extraction via BARTpho
    fused_text = f"{text} . Lời thoại: {audio_transcript}" if audio_transcript else text
    if fused_text and MODELS.get("bartpho_predictor") is not None:
        try:
            with _SLOW_PATH_LOCK, torch.inference_mode():
                res = MODELS["bartpho_predictor"].predict(fused_text)
            triplets = res.get("triplets", [])
        except Exception as e:
            print(f"[SlowPath] BARTpho ASTE error: {e}")

    # Fallback to Fast Path if BARTpho produced empty results
    if not triplets and text:
        triplets = execute_fast_path(text)

    # Visual and language predictions remain separate from incident verification.
    content_score, reason = incident_score(text)
    return {
        "visual_prediction": visual_result,
        "audio_transcript": audio_transcript,
        "aste_triplets": triplets,
        "content_reason": reason,
        "content_confidence_score": content_score
    }


# =============================================================================
# API ENDPOINTS
# =============================================================================
@app.get("/")
@app.get("/health")
def health_check():
    """Health check reporting active status of all 4 models."""
    vram_mb = torch.cuda.memory_allocated(DEVICE) / (1024 * 1024) if torch.cuda.is_available() else 0
    return {
        "status": "healthy",
        "ha1_revision": MODELS.get("ha1_revision"),
        "service": "RadiNet Multimodal AI Microservice v2.0",
        "port": PORT,
        "device": DEVICE_STR,
        "vram_allocated_mb": round(vram_mb, 1),
        "models": {
            "branch_1_phobert_fast": "active" if MODELS["phobert_fast"] else "mock_fallback",
            "branch_2_clip_vision": "active" if MODELS["clip_model"] else "mock_fallback",
            "branch_2_whisper_asr": "active" if MODELS["whisper_model"] else "mock_fallback",
            "branch_2_bartpho_aste": "active" if MODELS["bartpho_predictor"] else "mock_fallback"
        },
        "timestamp": int(time.time())
    }


@app.post("/api/v1/predict-fast")
def predict_fast(req: FastPredictionRequest):
    """
    Branch 1: Fast Path Endpoint (Text-Only).
    Strict SLA: <= 35ms. Zero-hallucination verbatim span extraction via PhoBERT.
    """
    t0 = time.time()
    triplets = execute_fast_path(req.text)
    latency_ms = round((time.time() - t0) * 1000, 2)

    return {
        "status": "success",
        "branch": "fast_path",
        "post_id": req.post_id,
        "latency_ms": latency_ms,
        "triplets": triplets,
        "visual_verified": False,
        "content_confidence_score": incident_score(req.text)[0]
    }


@app.post("/api/v1/predict-slow")
def predict_slow(req: SlowPredictionRequest):
    """
    Branch 2: Slow Path Endpoint (Multimodal Video/Audio).
    SLA: <= 10.0s. Runs CLIP keyframe verification + PhoWhisper ASR + BARTpho fusion.
    """
    t0 = time.time()
    canonical_url = req.video_url or (req.media_urls[0] if req.media_urls else None)
    res = execute_slow_path(req.text or "", canonical_url)
    latency_ms = round((time.time() - t0) * 1000, 2)

    return {
        "status": "success",
        "branch": "slow_path",
        "post_id": req.post_id,
        "latency_ms": latency_ms,
        **res
    }


@app.post("/api/v1/predict-multimodal")
def predict_multimodal(req: UnifiedPredictionRequest):
    """
    Canonical Endpoint: Auto-routes to Fast Path or Slow Path.
    Maintains 100% backward compatibility with pipeline/veracity_checker.py.
    """
    t0 = time.time()
    canonical_url = req.video_url or (req.media_urls[0] if req.media_urls else None)
    has_media = bool(canonical_url or req.media_urls)

    if has_media:
        # Route to Branch 2: Slow Path
        slow_res = execute_slow_path(req.text or "", canonical_url)
        latency_ms = round((time.time() - t0) * 1000, 2)
        return {
            "status": "success",
            "branch": "slow_path",
            "post_id": req.post_id,
            "latency_ms": latency_ms,
            **slow_res
        }
    else:
        # Route to Branch 1: Fast Path (<=10ms response)
        triplets = execute_fast_path(req.text or "")
        latency_ms = round((time.time() - t0) * 1000, 2)
        return {
            "status": "success",
            "branch": "fast_path",
            "post_id": req.post_id,
            "latency_ms": latency_ms,
            "visual_prediction": {
                "is_flood": False,
                "confidence": 0.50,
                "water_level_detected": "normal"
            },
            "audio_transcript": "",
            "aste_triplets": triplets,
            "content_confidence_score": incident_score(req.text)[0]
        }


# =============================================================================
# CLI RUNNER
# =============================================================================
def run_ai_service(host: str = "0.0.0.0", port: int = PORT):
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    print(f"[*] Starting RadiNet AI Microservice on http://{host}:{port}")
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="RadiNet Multimodal AI Microservice v2.0")
    parser.add_argument("--port", type=int, default=PORT, help="Port to listen on (default: 8001)")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host interface (default: 0.0.0.0)")
    args = parser.parse_args()
    run_ai_service(host=args.host, port=args.port)
