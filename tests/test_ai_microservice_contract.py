# -*- coding: utf-8 -*-
"""Fast mock-based contract tests for `ai_microservice.py` and `VeracityChecker` (<1s, no GPU/checkpoints)."""

import io
import json
import os
import sys
import time
import urllib.error
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from urllib.parse import urlsplit

import numpy as np
import torch
from fastapi.testclient import TestClient
from PIL import Image

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from bigdata.ai_service import ai_microservice as ai
from pipeline.veracity_checker import VeracityChecker


class _JsonBytesResponse(io.BytesIO):
    def __init__(self, body: bytes, status: int = 200):
        super().__init__(body)
        self.status = status


def _dummy_jpeg_bytes() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (8, 8), color=(0, 80, 160)).save(buf, format="JPEG")
    return buf.getvalue()


def _dummy_wav_bytes() -> bytes:
    import wave

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(np.zeros(3200, dtype=np.int16).tobytes())
    return buf.getvalue()


class _StubClipModel:
    def __call__(self, **kwargs):
        # Index 0 ("flooded street") dominates softmax
        return SimpleNamespace(logits_per_image=torch.tensor([[8.0, 0.0, 0.0]], dtype=torch.float32))


class _StubClipProcessor:
    def __call__(self, text, images, return_tensors, padding):
        class _Batch(dict):
            def to(self, device):
                return self

        return _Batch({"pixel_values": torch.zeros((1, 3, 8, 8))})


class _StubWhisperModel:
    dtype = torch.float32

    def generate(self, feat, language="vi", task="transcribe"):
        return torch.tensor([[1, 2, 3]])


class _StubWhisperProcessor:
    def __call__(self, raw_audio, sampling_rate, return_tensors):
        return SimpleNamespace(input_features=torch.zeros((1, 80, 10), dtype=torch.float32))

    def batch_decode(self, pred_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False):
        return ["ngập lút bánh xe trước chợ"]


def _with_mocked_models(models_override):
    merged = {
        "phobert_fast": None,
        "clip_model": None,
        "clip_processor": None,
        "whisper_model": None,
        "whisper_processor": None,
        "bartpho_predictor": None,
        "device": "cpu",
        "is_ready": True,
    }
    merged.update(models_override)
    return patch.dict(ai.MODELS, merged, clear=True)


class AIMicroserviceContractTests(unittest.TestCase):
    def test_health_reports_mock_fallback_and_active_states(self):
        with patch.object(ai, "load_all_models"):
            with _with_mocked_models({}):
                with TestClient(ai.app) as client:
                    h = client.get("/health").json()
                self.assertEqual(h["status"], "healthy")
                self.assertEqual(
                    h["models"],
                    {
                        "branch_1_phobert_fast": "mock_fallback",
                        "branch_2_clip_vision": "mock_fallback",
                        "branch_2_whisper_asr": "mock_fallback",
                        "branch_2_bartpho_aste": "mock_fallback",
                    },
                )

            with _with_mocked_models(
                {
                    "phobert_fast": object(),
                    "clip_model": object(),
                    "whisper_model": object(),
                    "bartpho_predictor": object(),
                }
            ):
                with TestClient(ai.app) as client:
                    h = client.get("/health").json()
                self.assertTrue(all(v == "active" for v in h["models"].values()))

    def test_fast_path_respects_active_model_empty_vs_heuristic_fallback(self):
        mock_phobert = MagicMock()
        mock_phobert.predict.side_effect = [
            [{"aspect": "Võ Văn Ngân", "opinion": "ngập sâu", "polarity": "NEG", "confidence": 0.98}],
            [],
        ]
        with patch.object(ai, "load_all_models"):
            with _with_mocked_models({"phobert_fast": mock_phobert}):
                with TestClient(ai.app) as client:
                    flood_res = client.post("/api/v1/predict-fast", json={"text": "Đường Võ Văn Ngân ngập sâu"}).json()
                    self.assertEqual(flood_res["status"], "success")
                    self.assertEqual(flood_res["branch"], "fast_path")
                    self.assertEqual(flood_res["content_confidence_score"], 0.85)
                    self.assertEqual(flood_res["triplets"][0]["aspect"], "Võ Văn Ngân")

                    # When active PhoBERT predicts [] (even if text contains "ngập"), do NOT trigger mock heuristic
                    spam_res = client.post("/api/v1/predict-fast", json={"text": "Phòng trọ ngập tràn ánh sáng"}).json()
                    self.assertEqual(spam_res["triplets"], [])
                    self.assertEqual(spam_res["content_confidence_score"], 0.40)

            # When phobert_fast is None, graceful heuristic fallback kicks in
            with _with_mocked_models({"phobert_fast": None}):
                with TestClient(ai.app) as client:
                    fb = client.post("/api/v1/predict-fast", json={"text": "Đường đang ngập nặng"}).json()
                    self.assertEqual(fb["content_confidence_score"], 0.85)
                    self.assertEqual(fb["triplets"][0]["aspect"], "Điểm ngập đô thị")

    def test_slow_path_and_multimodal_auto_routing(self):
        mock_phobert = MagicMock()
        mock_phobert.predict.return_value = [
            {"aspect": "Thảo Điền", "opinion": "nước đã rút sạch", "polarity": "POS", "confidence": 0.95}
        ]
        mock_bartpho = MagicMock()
        mock_bartpho.predict.return_value = {
            "triplets": [{"aspect": "chợ", "opinion": "ngập lút bánh xe", "polarity": "NEG"}]
        }

        with (
            patch.object(ai, "load_all_models"),
            patch.object(ai, "stream_thumbnail_in_memory", return_value=_dummy_jpeg_bytes()),
            patch.object(ai, "stream_audio_in_memory", return_value=_dummy_wav_bytes()),
            _with_mocked_models(
                {
                    "phobert_fast": mock_phobert,
                    "clip_model": _StubClipModel(),
                    "clip_processor": _StubClipProcessor(),
                    "whisper_model": _StubWhisperModel(),
                    "whisper_processor": _StubWhisperProcessor(),
                    "bartpho_predictor": mock_bartpho,
                }
            ),
        ):
            with TestClient(ai.app) as client:
                # 1. Text-only -> fast_path
                fast = client.post(
                    "/api/v1/predict-multimodal",
                    json={"post_id": "m1", "text": "Đoạn Thảo Điền nước đã rút sạch"},
                ).json()
                self.assertEqual(fast["branch"], "fast_path")
                self.assertEqual(fast["aste_triplets"][0]["polarity"], "POS")
                self.assertEqual(fast["visual_prediction"]["is_flood"], False)
                self.assertEqual(fast["audio_transcript"], "")

                # 2. Video media -> slow_path fusing caption + ASR transcript
                slow = client.post(
                    "/api/v1/predict-multimodal",
                    json={"post_id": "m2", "text": "Mưa lớn quá", "video_url": "https://tiktok.com/@test/video/1"},
                ).json()
                self.assertEqual(slow["branch"], "slow_path")
                self.assertEqual(slow["visual_prediction"]["is_flood"], True)
                self.assertEqual(slow["visual_prediction"]["water_level_detected"], "deep")
                self.assertEqual(slow["audio_transcript"], "ngập lút bánh xe trước chợ")
                mock_bartpho.predict.assert_called_once_with("Mưa lớn quá . Lời thoại: ngập lút bánh xe trước chợ")
                self.assertEqual(slow["aste_triplets"][0]["aspect"], "chợ")
                self.assertEqual(slow["content_confidence_score"], 0.95)

                # 3. Slow Path falls back to Fast Path when BARTpho returns empty triplets
                mock_bartpho.predict.return_value = {"triplets": []}
                slow_fb = client.post(
                    "/api/v1/predict-slow",
                    json={"post_id": "m3", "text": "Đoạn Thảo Điền nước đã rút sạch"},
                ).json()
                self.assertEqual(slow_fb["branch"], "slow_path")
                self.assertEqual(slow_fb["aste_triplets"][0]["aspect"], "Thảo Điền")
                self.assertEqual(slow_fb["aste_triplets"][0]["polarity"], "POS")


class VeracityCheckerIntegrationTests(unittest.TestCase):
    def _route_urlopen_to_client(self, client: TestClient):
        def _fake_urlopen(req, timeout=None):
            path = urlsplit(req.full_url).path
            resp = client.post(path, content=req.data, headers={"Content-Type": "application/json"})
            return _JsonBytesResponse(resp.content, status=resp.status_code)

        return patch("pipeline.veracity_checker.urllib.request.urlopen", side_effect=_fake_urlopen)

    def test_veracity_checker_consumes_fast_and_slow_path_responses_cleanly(self):
        mock_phobert = MagicMock()
        mock_phobert.predict.side_effect = [
            [{"aspect": "Nguyễn Hữu Cảnh", "opinion": "ngập lút bánh xe", "polarity": "NEG", "confidence": 0.97}],
            [{"aspect": "Thảo Điền", "opinion": "nước rút khô ráo", "polarity": "POS", "confidence": 0.96}],
            [],  # spam / out-of-scope rejection
            [
                {"aspect": "TP. Hồ Chí Minh", "opinion": "ngập lút bánh xe", "polarity": "NEG", "grounding_provenance": "DOC_FALLBACK", "confidence": 0.99},
                {"aspect": "Nguyễn Hữu Cảnh", "opinion": "ngập lút bánh xe", "polarity": "NEG", "grounding_provenance": "SPAN_MATCHED", "confidence": 0.97},
            ],
        ]
        mock_bartpho = MagicMock()
        mock_bartpho.predict.return_value = {
            "triplets": [{"aspect": "Quốc lộ 13", "opinion": "ngập sâu", "polarity": "NEG"}]
        }

        checker = VeracityChecker(enable_weather_check=False)
        now = int(time.time())

        with (
            patch.object(ai, "load_all_models"),
            patch.object(ai, "stream_thumbnail_in_memory", return_value=_dummy_jpeg_bytes()),
            patch.object(ai, "stream_audio_in_memory", return_value=_dummy_wav_bytes()),
            _with_mocked_models(
                {
                    "phobert_fast": mock_phobert,
                    "clip_model": _StubClipModel(),
                    "clip_processor": _StubClipProcessor(),
                    "whisper_model": _StubWhisperModel(),
                    "whisper_processor": _StubWhisperProcessor(),
                    "bartpho_predictor": mock_bartpho,
                }
            ),
            TestClient(ai.app) as client,
            self._route_urlopen_to_client(client),
        ):
            # 1. Fast Path NEG
            ev_neg = checker.verify_event({
                "id": "e1",
                "text": "Đường Nguyễn Hữu Cảnh ngập lút bánh xe",
                "create_time": now,
                "location": {"street": "Nguyễn Hữu Cảnh", "lat": 10.79, "lon": 106.72},
            })
            self.assertEqual(ev_neg["veracity"]["content_check"]["source"], "friend_multimodal_ai")
            self.assertEqual(ev_neg["veracity"]["content_check"]["branch"], "fast_path")
            self.assertEqual(ev_neg["veracity"]["content_check"]["content_score"], 0.85)
            self.assertEqual(ev_neg["opinion"], "ngập lút bánh xe")
            self.assertEqual(ev_neg["polarity"], "NEG")
            self.assertEqual(ev_neg["sentiment"], "negative")
            self.assertEqual(ev_neg["triplets"][0]["aspect"], "Nguyễn Hữu Cảnh")

            # 2. Fast Path POS recovery
            ev_pos = checker.verify_event({
                "id": "e2",
                "text": "Thảo Điền nước rút khô ráo rồi",
                "create_time": now,
                "location": {"street": "Thảo Điền", "lat": 10.80, "lon": 106.73},
            })
            self.assertEqual(ev_pos["polarity"], "POS")
            self.assertEqual(ev_pos["sentiment"], "positive")
            self.assertEqual(ev_pos["opinion"], "nước rút khô ráo")

            # 3. Fast Path empty [] (non-flood / noise) lowers content score cleanly
            ev_empty = checker.verify_event({
                "id": "e3",
                "text": "Cho thuê phòng trọ ngập tràn ánh sáng",
                "create_time": now,
                "location": {"lat": 10.78, "lon": 106.70},
            })
            self.assertEqual(ev_empty["veracity"]["content_check"]["source"], "friend_multimodal_ai")
            self.assertEqual(ev_empty["veracity"]["content_check"]["triplets"], [])
            self.assertEqual(ev_empty["veracity"]["content_check"]["content_score"], 0.40)

            # 4. Slow Path video URL -> visual verified + transcript + ASTE
            ev_video = checker.verify_event({
                "id": "e4",
                "text": "Quốc lộ 13 mưa lớn",
                "url": "https://www.tiktok.com/@user/video/123",
                "create_time": now,
                "location": {"street": "Quốc lộ 13", "lat": 10.84, "lon": 106.71},
            })
            cc_vid = ev_video["veracity"]["content_check"]
            self.assertEqual(cc_vid["source"], "friend_multimodal_ai")
            self.assertEqual(cc_vid["branch"], "slow_path")
            self.assertTrue(cc_vid["visual_verified"])
            self.assertEqual(cc_vid["audio_transcript"], "ngập lút bánh xe trước chợ")
            self.assertEqual(cc_vid["triplets"][0]["aspect"], "Quốc lộ 13")

            # 5. Pre-annotated Simulation event: live AI overrides display triplets while preserving pinned GIS location
            pinned_loc = {
                "street": "Đường Nguyễn Hữu Cảnh",
                "ward": "Phường Thạnh Mỹ Tây",
                "lat": 10.790123,
                "lon": 106.718456,
                "coordinate_kind": "osm_road_centerline",
            }
            ev_sim = checker.verify_event({
                "id": "sim_1",
                "platform": "simulation",
                "text": "Đường Nguyễn Hữu Cảnh ngập lút bánh xe",
                "create_time": now,
                "aspect": "Old Label",
                "opinion": "ngập nhẹ cũ",
                "polarity": "NEU",
                "triplets": [{"aspect": "Old Label", "opinion": "ngập nhẹ cũ", "polarity": "NEU"}],
                "location": dict(pinned_loc),
            })
            self.assertEqual(ev_sim["aspect"], "Nguyễn Hữu Cảnh")
            self.assertEqual(ev_sim["opinion"], "ngập lút bánh xe")
            self.assertEqual(ev_sim["polarity"], "NEG")
            self.assertEqual(ev_sim["triplets"][0]["opinion"], "ngập lút bánh xe")
            self.assertEqual(ev_sim["location"], pinned_loc)

    def test_veracity_checker_falls_back_cleanly_when_service_unreachable(self):
        checker = VeracityChecker(enable_weather_check=False)
        with patch("pipeline.veracity_checker.urllib.request.urlopen", side_effect=urllib.error.URLError("down")):
            res = checker.evaluate_content_ai({
                "id": "e_offline",
                "text": "Đường Võ Văn Ngân ngập sâu xe chết máy",
                "location": {"display_name": "Võ Văn Ngân"},
            })
        self.assertEqual(res["source"], "heuristic_baseline")
        self.assertEqual(res["fallback_reason"], "ai_unreachable")
        self.assertGreaterEqual(res["content_score"], 0.75)


if __name__ == "__main__":
    unittest.main()
