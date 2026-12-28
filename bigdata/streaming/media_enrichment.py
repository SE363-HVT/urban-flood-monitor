"""Bounded media inference. Only the streaming thread mutates serving records."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from time import monotonic

from pipeline.spatio_temporal_clusterer import veracity_bucket


class MediaEnrichment:
    def __init__(self, checker, capacity=4, queue_timeout=30):
        self.checker = checker
        self.capacity = capacity
        self.queue_timeout = queue_timeout
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="media")
        self.pending = {}

    def submit(self, event):
        if (veracity_bucket(event) == "rejected"
                or event.get("crawler_source") == "simulation_replayer"
                or str(event.get("platform", "")).lower() in ("simulation", "sim")
                or event["canonical_id"].startswith("sim_")):
            return
        url = str(event.get("url") or "").lower()
        if not (event.get("video_url") or event.get("media_urls")
                or any(s in url for s in ("tiktok.com", "youtube.com", "youtu.be", "/reel/", "video"))):
            return
        key = event["canonical_id"], event["report_version"]
        if key not in self.pending:
            if len(self.pending) >= self.capacity:
                event["media_enrichment"] = {"state": "queue_full"}
                return
            self.pending[key] = self.pool.submit(self._infer, deepcopy(event), monotonic())
        event["media_enrichment"] = {"state": "pending"}

    def _infer(self, event, queued):
        if monotonic() - queued > self.queue_timeout:
            return {"state": "expired"}
        result = self.checker.evaluate_content_ai(event)
        if result.get("branch") != "slow_path":
            return {"state": "unavailable", "reason": result.get("slow_path_fallback")
                    or result.get("fallback_reason") or "no_media_result"}
        observed = result.get("visual_checked") or result.get("audio_transcript")
        return {"state": "completed" if observed else "no_evidence", "result": result}

    def drain(self, recent):
        for key, job in list(self.pending.items()):
            if not job.done():
                continue
            del self.pending[key]
            event = recent.get(key[0])
            if not event or event.get("report_version") != key[1]:
                continue
            try:
                event["media_enrichment"] = job.result()
            except Exception as exc:
                event["media_enrichment"] = {"state": "failed", "reason": type(exc).__name__}
            yield event

    def close(self):
        self.pool.shutdown(wait=False, cancel_futures=True)
