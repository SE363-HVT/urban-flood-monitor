#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI/llm/nvidia_kimi_client.py
--------------------------------------------------------------------------------
Lightweight CPU-only client for `moonshotai/kimi-k3.1-pro` via NVIDIA NIM API
(https://integrate.api.nvidia.com/v1/chat/completions).

Features:
  - Reads `NVIDIA_LLM_API_KEY` from `.env` (via `core.config` or direct `.env` fallback).
  - Supports text-only and multimodal (local image -> base64 data URL or HTTP URL) requests.
  - Supports `reasoning_effort` ("low" / "medium" / "high"), `seed`, non-streaming, and SSE streaming.
  - Thread-safe RPM rate limiter + `Retry-After` backoff + parallel CPU `batch_chat`.
"""

from __future__ import annotations

import argparse
import base64
import concurrent.futures
import json
import mimetypes
import os
import sys
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Union

import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    import core.config  # noqa: F401 - loads local .env into os.environ
except Exception:
    pass


DEFAULT_BASE_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
DEFAULT_MODEL = "moonshotai/kimi-k3.1-pro"
DEFAULT_API_KEY_ENV = "NVIDIA_LLM_API_KEY"


def _load_env_fallback(key: str) -> str:
    val = os.environ.get(key, "").strip()
    if val:
        return val
    env_path = PROJECT_ROOT / ".env"
    if env_path.is_file():
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == key:
                return v.strip().strip('"').strip("'")
    return ""


def encode_image_to_data_url(image_path: Union[str, Path]) -> str:
    """Read a local image file and encode it as a `data:<mime>;base64,...` URL."""
    path = Path(image_path)
    if not path.is_file():
        raise FileNotFoundError(f"Image file not found: {path}")
    mime_type, _ = mimetypes.guess_type(str(path))
    if not mime_type:
        mime_type = "image/jpeg"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime_type};base64,{b64}"


def build_user_content(
    text: str,
    image_paths: Optional[Sequence[Union[str, Path]]] = None,
    image_urls: Optional[Sequence[str]] = None,
) -> Union[str, List[Dict[str, Any]]]:
    """Build either a plain text string or OpenAI-compatible multimodal blocks."""
    has_images = bool(image_paths) or bool(image_urls)
    if not has_images:
        return text

    blocks: List[Dict[str, Any]] = [{"type": "text", "text": text}]
    for img_path in image_paths or []:
        blocks.append(
            {
                "type": "image_url",
                "image_url": {"url": encode_image_to_data_url(img_path)},
            }
        )
    for url in image_urls or []:
        blocks.append({"type": "image_url", "image_url": {"url": url}})
    return blocks


class NvidiaKimiClient:
    """Thread-safe HTTP client for NVIDIA NIM `moonshotai/kimi-k3.1-pro`."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        model: str = DEFAULT_MODEL,
        timeout: int = 120,
        max_retries: int = 6,
        rpm: Optional[float] = 35.0,
    ) -> None:
        self.api_key = (api_key or _load_env_fallback(DEFAULT_API_KEY_ENV)).strip()
        if not self.api_key:
            raise ValueError(
                f"Missing {DEFAULT_API_KEY_ENV}. Add `{DEFAULT_API_KEY_ENV}=...` to .env or pass api_key."
            )
        self.base_url = base_url
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self._min_interval = 60.0 / rpm if rpm and rpm > 0 else 0.0
        self._rate_lock = threading.Lock()
        self._next_allowed = 0.0

    def _wait_rate_limit(self) -> None:
        if self._min_interval <= 0:
            return
        with self._rate_lock:
            now = time.monotonic()
            wait_sec = self._next_allowed - now
            if wait_sec > 0:
                self._next_allowed += self._min_interval
            else:
                self._next_allowed = now + self._min_interval
                wait_sec = 0.0
        if wait_sec > 0:
            time.sleep(wait_sec)

    def _headers(self, stream: bool) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "text/event-stream" if stream else "application/json",
            "Content-Type": "application/json",
        }

    def chat_messages(
        self,
        messages: List[Dict[str, Any]],
        *,
        temperature: float = 0.0,
        max_tokens: int = 2048,
        seed: Optional[int] = 42,
        reasoning_effort: Optional[str] = "low",
        stream: bool = False,
        on_token: Optional[Callable[[str], None]] = None,
    ) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": stream,
        }
        if seed is not None:
            payload["seed"] = seed
        if reasoning_effort is not None:
            payload["reasoning_effort"] = reasoning_effort

        last_err: Optional[Exception] = None
        for attempt in range(self.max_retries):
            self._wait_rate_limit()
            t0 = time.time()
            try:
                resp = requests.post(
                    self.base_url,
                    headers=self._headers(stream),
                    json=payload,
                    timeout=self.timeout,
                    stream=stream,
                )
                status = resp.status_code
                if status != 200:
                    err_body = resp.text[:500]
                    last_err = RuntimeError(f"HTTP {status}: {err_body}")
                    if status == 429 and attempt + 1 < self.max_retries:
                        retry_after = resp.headers.get("Retry-After") or resp.headers.get("retry-after")
                        try:
                            sleep_sec = float(retry_after) + 2.0 if retry_after else min(65.0, 10.0 * (attempt + 1))
                        except ValueError:
                            sleep_sec = min(65.0, 10.0 * (attempt + 1))
                        time.sleep(sleep_sec)
                        continue
                    if status in (500, 502, 503, 504) and attempt + 1 < self.max_retries:
                        time.sleep(1.5 * (attempt + 1))
                        continue
                    raise last_err

                if not stream:
                    data = resp.json()
                    msg = data["choices"][0]["message"]
                    return {
                        "content": msg.get("content") or "",
                        "reasoning": msg.get("reasoning") or msg.get("reasoning_content") or "",
                        "usage": data.get("usage") or {},
                        "http_status": status,
                        "duration_sec": round(time.time() - t0, 3),
                        "raw": data,
                    }

                content_parts: List[str] = []
                reasoning_parts: List[str] = []
                usage: Dict[str, Any] = {}
                for raw_line in resp.iter_lines(decode_unicode=True):
                    if not raw_line:
                        continue
                    line = raw_line.strip()
                    if not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data_str)
                    except json.JSONDecodeError:
                        continue
                    if chunk.get("usage"):
                        usage = chunk["usage"]
                    choices = chunk.get("choices") or []
                    if not choices:
                        continue
                    delta = choices[0].get("delta") or {}
                    tok = delta.get("content")
                    if tok:
                        content_parts.append(tok)
                        if on_token is not None:
                            on_token(tok)
                    r_tok = delta.get("reasoning") or delta.get("reasoning_content")
                    if r_tok:
                        reasoning_parts.append(r_tok)

                return {
                    "content": "".join(content_parts),
                    "reasoning": "".join(reasoning_parts),
                    "usage": usage,
                    "http_status": status,
                    "duration_sec": round(time.time() - t0, 3),
                }
            except Exception as exc:
                last_err = exc
                if attempt + 1 < self.max_retries:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                raise

        raise RuntimeError(f"NVIDIA Kimi request failed after {self.max_retries} attempts: {last_err}")

    def chat(
        self,
        prompt: str,
        *,
        system_prompt: Optional[str] = None,
        image_paths: Optional[Sequence[Union[str, Path]]] = None,
        image_urls: Optional[Sequence[str]] = None,
        temperature: float = 0.0,
        max_tokens: int = 2048,
        seed: Optional[int] = 42,
        reasoning_effort: Optional[str] = "low",
        stream: bool = False,
        on_token: Optional[Callable[[str], None]] = None,
    ) -> Dict[str, Any]:
        messages: List[Dict[str, Any]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append(
            {
                "role": "user",
                "content": build_user_content(prompt, image_paths=image_paths, image_urls=image_urls),
            }
        )
        return self.chat_messages(
            messages,
            temperature=temperature,
            max_tokens=max_tokens,
            seed=seed,
            reasoning_effort=reasoning_effort,
            stream=stream,
            on_token=on_token,
        )

    def batch_chat(
        self,
        prompts: Iterable[str],
        *,
        system_prompt: Optional[str] = None,
        workers: int = 4,
        temperature: float = 0.0,
        max_tokens: int = 2048,
        reasoning_effort: Optional[str] = "low",
    ) -> List[Dict[str, Any]]:
        """Run many text prompts concurrently on CPU threads (respecting RPM limit)."""
        prompt_list = list(prompts)
        results: List[Optional[Dict[str, Any]]] = [None] * len(prompt_list)

        def _worker(idx: int, text: str) -> tuple[int, Dict[str, Any]]:
            res = self.chat(
                text,
                system_prompt=system_prompt,
                temperature=temperature,
                max_tokens=max_tokens,
                reasoning_effort=reasoning_effort,
                stream=False,
            )
            return idx, res

        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            futs = [pool.submit(_worker, i, p) for i, p in enumerate(prompt_list)]
            for fut in concurrent.futures.as_completed(futs):
                idx, res = fut.result()
                results[idx] = res

        return [r for r in results if r is not None]


def main() -> None:
    parser = argparse.ArgumentParser(description="Call moonshotai/kimi-k3.1-pro via NVIDIA NIM API (CPU-only)")
    parser.add_argument("--prompt", type=str, required=True, help="User prompt text")
    parser.add_argument("--system", type=str, default=None, help="Optional system prompt")
    parser.add_argument("--image", type=str, action="append", default=None, help="Optional local image path (repeatable)")
    parser.add_argument("--image_url", type=str, action="append", default=None, help="Optional remote image URL (repeatable)")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max_tokens", type=int, default=2048)
    parser.add_argument("--reasoning_effort", type=str, default="low", choices=["low", "medium", "high"])
    parser.add_argument("--stream", action="store_true", help="Stream tokens to stdout")
    args = parser.parse_args()

    client = NvidiaKimiClient()
    if args.stream:
        res = client.chat(
            args.prompt,
            system_prompt=args.system,
            image_paths=args.image,
            image_urls=args.image_url,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
            reasoning_effort=args.reasoning_effort,
            stream=True,
            on_token=lambda tok: print(tok, end="", flush=True),
        )
        print(f"\n\n[Done in {res['duration_sec']}s]")
    else:
        res = client.chat(
            args.prompt,
            system_prompt=args.system,
            image_paths=args.image,
            image_urls=args.image_url,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
            reasoning_effort=args.reasoning_effort,
            stream=False,
        )
        print(res["content"])
        print(f"\n[Done in {res['duration_sec']}s | usage={res.get('usage')}]")


if __name__ == "__main__":
    main()
