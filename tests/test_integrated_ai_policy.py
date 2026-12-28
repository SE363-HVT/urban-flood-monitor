import time
import unittest
import unicodedata
from threading import Event
from unittest.mock import Mock, patch

from bigdata.streaming.media_enrichment import MediaEnrichment
from core.gazetteer import match_hotspot
from dashboard import server
from pipeline.spatio_temporal_clusterer import SpatioTemporalClusterer
from pipeline.veracity_checker import VeracityChecker


def report(cid, status):
    return dict(canonical_id=cid, create_time=int(time.time()), report_version="v1",
                veracity={"status": status}, media_urls=["https://example.invalid/media"],
                location=dict(street="A", lat=10.8, lon=106.7, precision="street"))


class IntegratedPolicy(unittest.TestCase):
    def test_compact_wards(self):
        for tag in ("#hunglongbinhchanh", "#BìnhChánhHưngLong",
                    unicodedata.normalize("NFD", "#HưngLongBìnhChánh")):
            match = match_hotspot("Ngập sâu " + tag)
            self.assertEqual((match["ward"], match["precision"]), ("Xã Hưng Long", "ward"))
            self.assertEqual(match["resolution_reason"], "joined_admin_hashtag")
        self.assertEqual(match_hotspot("#binhchieuthuduc")["ward"], "Phường Tam Bình")

    def test_abstains_on_ambiguous_or_outside_tags(self):
        for text in ("#xathanhan", "abc#hunglongbinhchanh", "#hunglongbinhchanh123",
                     "#hunglongbinhchanh #binhchieuthuduc", "#hunglongbinhchanh #hanoi",
                     "Hà Nội ngập #hunglongbinhchanh"):
            self.assertIsNone(match_hotspot(text), text)
        text = "Đường Tô Ngọc Vân, Thủ Đức"
        self.assertEqual(match_hotspot(text)["street"], match_hotspot(text+" #hunglongbinhchanh")["street"])

    def test_triplet_cannot_override_noise_or_fabricate_consensus(self):
        checker = VeracityChecker()
        with patch("urllib.request.urlopen") as urlopen, patch.object(checker, "check_weather_plausibility", return_value={"score": 1}):
            response = urlopen.return_value.__enter__.return_value
            response.status = 200
            response.read.return_value = b'{"status":"success","aste_triplets":[{"aspect":"A","opinion":"X"}],"content_confidence_score":1}'
            for i in range(4):
                item = report(str(i), "unverified")
                item.update(text="Cho thuê phòng trọ ngập tràn ánh sáng", lat=10.8, lon=106.7)
                v = checker.verify_event(item, defer_media=True)["veracity"]
                self.assertEqual(v["status"], "rejected")
                self.assertTrue(v["content_check"]["triplets"])
                self.assertEqual(v["component_scores"]["content_score"], .15)
            self.assertFalse(checker.recent_events)

    def test_cluster_and_snapshot_boundaries(self):
        items = [report(str(i), status) for i, status in enumerate(("confirmed", "rejected", "suspect", None))]
        clusters = SpatioTemporalClusterer().cluster_events(items)
        self.assertEqual(sorted(e["report_count"] for e in clusters), [1, 1, 2])
        with patch.object(server, "_SNAPSHOT", None), patch.object(server, "get_redis_client", return_value=None), \
             patch.dict(server.GLOBAL_STATE, events=clusters), patch("builtins.open", side_effect=FileNotFoundError):
            snapshot = server.get_serving_snapshot()
            self.assertEqual([e["report_ids"] for e in snapshot["events"]], [["0"]])
            self.assertEqual(snapshot["review"][0]["report_ids"], ["2", "3"])

    def test_consensus_does_not_use_later_reports_even_when_they_finish_first(self):
        checker = VeracityChecker()
        now = int(time.time())
        items = [dict(report(str(i), "unverified"), create_time=now+i, text="Đường A ngập sâu")
                 for i in (3, 1, 2)]
        fast_done = Event()
        def predict(event, **kwargs):
            if event["canonical_id"] == "1":
                self.assertTrue(fast_done.wait(2))
            else:
                fast_done.set()
            return dict(content_score=.8, triplets=[])
        with patch.object(checker, "evaluate_content_ai", side_effect=predict), \
             patch.object(checker, "check_weather_plausibility", return_value={"score": .6}):
            reports = checker.verify_stream_batch(items)
            self.assertEqual([e["canonical_id"] for e in reports], ["1", "2", "3"])
            self.assertEqual([e["veracity"]["correlated_event_ids"] for e in reports],
                             [[], ["1"], ["1", "2"]])
            late = dict(items[0], canonical_id="late", create_time=now)
            self.assertEqual(checker.verify_event(late)["veracity"]["correlated_event_ids"], [])

    def test_dashboard_merges_only_within_one_status_and_supersedes_old_versions(self):
        original = report("a", "confirmed")
        review = report("b", "suspect")
        revised = report("a", "rejected")
        existing = server.merge_and_deduplicate_events([original], [review])
        self.assertEqual(len(existing), 2)
        final = server.merge_and_deduplicate_events(existing, [revised])
        self.assertEqual({e["canonical_id"]:e["veracity"]["status"] for e in final},
                         {"a":"rejected", "b":"suspect"})

    def test_media_flag_and_hearsay_cannot_raise_the_content_score(self):
        checker = VeracityChecker()
        with patch("urllib.request.urlopen", side_effect=OSError):
            for text in ("Đường A ngập sâu", "Mưa lớn quá", "Cho thuê phòng trọ ngập tràn ánh sáng"):
                event = dict(text=text, video_url="https://example.invalid/video")
                self.assertEqual(checker.evaluate_content_ai(event)["content_score"],
                                 checker.evaluate_content_ai(event, text_only=True)["content_score"])

    def test_bounded_worker_and_stale_result(self):
        start, release = Event(), Event()
        def slow(event):
            start.set()
            release.wait(5)
            return dict(branch="slow_path", audio_transcript="test")
        media = MediaEnrichment(Mock(evaluate_content_ai=slow), capacity=1)
        self.addCleanup(media.close)
        self.addCleanup(release.set)
        for item in (report("sim_01", "confirmed"), report("r", "rejected")):
            media.submit(item)
            self.assertNotIn("media_enrichment", item)
        first, second = report("a", "confirmed"), report("b", "suspect")
        media.submit(first)
        self.assertTrue(start.wait(2))
        media.submit(second)
        self.assertEqual(second["media_enrichment"]["state"], "queue_full")
        self.assertEqual(list(media.drain({"a": first})), [])
        release.set()
        next(iter(media.pending.values())).result(2)
        revised = dict(report("a", "confirmed"), report_version="v2")
        self.assertEqual(list(media.drain({"a": revised})), [])
        self.assertNotIn("media_enrichment", revised)

    def test_timeout_never_promotes_review(self):
        checker = Mock()
        checker.evaluate_content_ai.return_value = dict(branch="fast_path", slow_path_fallback="timeout")
        media = MediaEnrichment(checker)
        self.addCleanup(media.close)
        item = report("a", "suspect")
        media.submit(item)
        next(iter(media.pending.values())).result(2)
        self.assertEqual(list(media.drain({"a": item})), [item])
        self.assertEqual(item["media_enrichment"], {"state":"unavailable", "reason":"timeout"})
        self.assertEqual(item["veracity"]["status"], "suspect")
