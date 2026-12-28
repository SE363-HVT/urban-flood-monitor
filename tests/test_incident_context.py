import unittest
from datetime import datetime, timezone, timedelta
from unittest.mock import patch

from core.gazetteer import mentions_outside_service_area
from pipeline.incident_score import incident_score
from pipeline.veracity_checker import VeracityChecker


class IncidentContextTests(unittest.TestCase):
    def test_waiting_is_not_recovery(self):
        for phrase in ("đợi nước rút", "chờ cho nước rút", "đứng đợi cho nước rút"):
            self.assertEqual(incident_score(f"Đường ngập sâu, người dân {phrase}")[0], .8)
        for text in ("Nước đã rút, đường khô ráo", "Lúc trước ngập sâu, chờ nước rút. Giờ nước đã rút hết"):
            self.assertLessEqual(incident_score(text)[0], .45)

    def test_observation_and_forecast(self):
        self.assertEqual(incident_score("Triều cường đạt đỉnh, người dân bì bõm lội nước về nhà")[0], .8)
        self.assertEqual(incident_score("Mưa lớn khiến nhiều đường TP.HCM ngập sâu. Ngày mai có thể mưa tiếp.")[0], .8)
        for text in ("Dự báo ngày mai có thể ngập sâu", "Có thể mưa gây ngập, đề phòng ngập sâu",
                     "Các tuyến đường thường ngập sâu khi mưa", "Danh sách các tuyến đường ngập sâu",
                     "Buffet ngập hải sản ở Quận 1", "Một tuần ngập tràn âm thanh", "Không lo ngập do triều cường"):
            with self.subTest(text=text):
                self.assertLessEqual(incident_score(text)[0], .45)

    def test_explicit_media_day_uses_original_post_time(self):
        tz = timezone(timedelta(hours=7))
        posted = int(datetime(2026, 5, 18, 0, 5, tzinfo=tz).timestamp())
        text = "Đường A ngập sâu. Cập nhật video lúc 18:20p 15/5/2026"
        self.assertEqual(incident_score(text, published_at=posted)[1], "stale_clip")
        for caption in (text.replace("15/5", "17/5"), text.replace("15/5", "31/2"),
                        text.replace("video", "bản tin"), text + ". Clip ngày 18/5/2026"):
            self.assertNotEqual(incident_score(caption, published_at=posted)[1], "stale_clip")
        self.assertNotEqual(incident_score(text)[1], "stale_clip")
        with patch("urllib.request.urlopen", side_effect=OSError):
            checker = VeracityChecker()
            res = checker.verify_event(dict(text=text, create_time=posted, historical_timestamp=posted-3*86400))
            self.assertGreater(res['veracity']['component_scores']['content_score'], .45)

    def test_no_pin_on_dry_street_from_mixed_report(self):
        text = "Nhiều đường ở TP.HCM ngập sau mưa lớn, khu Nam khô ráo nhờ cống ngăn triều"
        self.assertGreater(incident_score(text, precision="city")[0], .45)
        self.assertLessEqual(incident_score(text, precision="street")[0], .45)

    def test_publisher_is_not_a_location(self):
        self.assertFalse(mentions_outside_service_area(
            "Sài Gòn mưa ngập. © Bản quyền của video này thuộc về Truyền Hình Đồng Tháp - đối tác"))
        self.assertTrue(mentions_outside_service_area("Đồng Tháp ngập sâu sau mưa lớn"))
        self.assertTrue(mentions_outside_service_area("Vành đai 3 và Đại lộ Thăng Long ngập sâu"))
