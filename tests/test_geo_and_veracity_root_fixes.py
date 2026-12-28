#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Regression test suite for root-cause fixes in Geolocation (core/road_geometry.py,
core/gazetteer.py) and Veracity/Text Guard (pipeline/event_processor.py, pipeline/veracity_checker.py).
"""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

LOCAL_OSM_INDEX = PROJECT_ROOT / "data" / "osm_named_roads.sqlite3"

from core import gazetteer as gz
from core.road_geometry import distance_m, representative_local_road
from pipeline.event_processor import contains_spam_or_noise, is_policy_or_forecast_non_incident
import pipeline.veracity_checker as vc_mod


class GeoRootCauseFixTests(unittest.TestCase):
    @unittest.skipUnless(LOCAL_OSM_INDEX.is_file(), "requires local OSM road index")
    def test_zero_far_jumps_across_all_curated_street_hotspots(self):
        """No anchored street hotspot may ever jump > 1.5 km to a namesake street in another city."""
        idx = str(LOCAL_OSM_INDEX)
        checked = set()
        for spot in gz.STREET_HOTSPOTS:
            name = spot.get("street") or spot.get("display_name", "")
            anchor = (spot["lat"], spot["lon"])
            key = (name, anchor)
            if key in checked:
                continue
            checked.add(key)
            pt = representative_local_road(idx, name, ward="", anchor=anchor)
            if pt is not None:
                dist = distance_m(anchor, pt)
                self.assertLessEqual(
                    dist, 1500.0, f"Far jump detected for {name}: {dist/1000:.2f} km from {anchor} to {pt}"
                )

    @unittest.skipUnless(LOCAL_OSM_INDEX.is_file(), "requires local OSM road index")
    @patch.dict(os.environ, {"RADINET_OSM_ROAD_INDEX": str(LOCAL_OSM_INDEX), "RADINET_NOMINATIM_SEARCH_URL": ""})
    def test_no_bogus_duong_o_extraction(self):
        for text in (
            "Mưa lớn kéo dài hàng giờ, nhiều tuyến đường ở TP.HCM ngập sâu - vov.vn",
            "Triều cường đạt đỉnh gây ngập nhiều tuyến đường ở TP.HCM",
            "Một số tuyến đường ở TP Hồ Chí Minh ngập sâu sau mưa lớn",
        ):
            m = gz.match_hotspot(text)
            self.assertIsNotNone(m)
            self.assertEqual(m["precision"], "city", f"Expected city for {text!r}, got {m}")
            self.assertNotEqual(m.get("street"), "Đường Ở")

    @unittest.skipUnless(LOCAL_OSM_INDEX.is_file(), "requires local OSM road index")
    @patch.dict(os.environ, {"RADINET_OSM_ROAD_INDEX": str(LOCAL_OSM_INDEX), "RADINET_NOMINATIM_SEARCH_URL": ""})
    def test_homonym_protection_phu_my_hung_and_tram_phu_an(self):
        # Phú Mỹ Hưng (District 7) must NEVER map to Xã An Nhơn Tây (Củ Chi, ~48 km away)
        m_pmh = gz.match_hotspot("Vì sao Phú Mỹ Hưng ít ngập giữa vùng Nam TP.HCM?")
        self.assertIsNotNone(m_pmh)
        self.assertNotEqual(m_pmh["ward"], "Xã An Nhơn Tây")
        self.assertLess(distance_m((m_pmh["lat"], m_pmh["lon"]), (10.729, 106.7215)), 3000.0)

        # Trạm Phú An (Saigon River station) must NEVER map to Phường Phú An (Bến Cát, ~40 km away)
        m_pa = gz.match_hotspot("Cảnh báo đỉnh triều TP.HCM tại trạm Phú An (sông Sài Gòn) vượt báo động 3")
        self.assertIsNotNone(m_pa)
        self.assertEqual(m_pa["precision"], "city")
        self.assertNotEqual(m_pa["ward"], "Phường Phú An")

    @unittest.skipUnless(LOCAL_OSM_INDEX.is_file(), "requires local OSM road index")
    @patch.dict(os.environ, {"RADINET_OSM_ROAD_INDEX": str(LOCAL_OSM_INDEX), "RADINET_NOMINATIM_SEARCH_URL": ""})
    def test_legacy_districts_do_not_collapse_to_single_ward_and_do_not_block_streets(self):
        for text in ("24 điểm mưa là ngập ở TP Thủ Đức", "Khắp TP.HCM mưa to, Gò Vấp cũ ngập lênh láng"):
            m = gz.match_hotspot(text)
            self.assertEqual(m["precision"], "city", f"Legacy district collapsed for {text!r}: {m}")

        # Explicit NQ 1685 ward still resolves to ward
        m_w = gz.match_hotspot("Nhiều hộ dân ở phường Thủ Đức (TPHCM) bị ngập sâu")
        self.assertEqual((m_w["precision"], m_w["ward"]), ("ward", "Phường Thủ Đức"))

        # Streets accompanied by legacy district names still resolve to street centerline
        m_st1 = gz.match_hotspot("đường Nguyễn Gia Trí, Bình Thạnh ngập gần nửa bánh xe")
        self.assertEqual(m_st1["precision"], "street")
        self.assertIn("Nguyễn Gia Trí", m_st1["street"])

        m_st2 = gz.match_hotspot("Nguyễn Hữu Cảnh, quận Bình Thạnh thất thủ sau mưa lớn")
        self.assertEqual(m_st2["precision"], "street")
        self.assertIn("Nguyễn Hữu Cảnh", m_st2["street"])

        # Curated POI preserved in OSM mode; named road prioritized over co-occurring POI
        m_poi = gz.match_hotspot("Chợ Thủ Đức dậy sóng sau cơn mưa lớn")
        self.assertEqual(m_poi["precision"], "street")
        m_both = gz.match_hotspot("Mưa lớn là đường Tô Ngọc Vân, chợ Thủ Đức thành sông")
        self.assertEqual(m_both["precision"], "street")
        self.assertIn("Tô Ngọc Vân", m_both["street"])

    @unittest.skipUnless(LOCAL_OSM_INDEX.is_file(), "requires local OSM road index")
    @patch.dict(os.environ, {"RADINET_OSM_ROAD_INDEX": str(LOCAL_OSM_INDEX), "RADINET_NOMINATIM_SEARCH_URL": ""})
    def test_three_region_greater_hcmc_namesake_disambiguation(self):
        """Bình Dương & Bà Rịa - Vũng Tàu remain first-class regions of Greater TP.HCM with zero 65 km cross-jumps."""
        # Trần Hưng Đạo in Vũng Tàu must resolve inside BR-VT (lat < 10.50, lon > 107.0), NOT Q.1/Q.5 TP.HCM!
        m_thd_vt = gz.match_hotspot("Đường Trần Hưng Đạo, Vũng Tàu ngập sâu sau mưa lớn")
        self.assertIsNotNone(m_thd_vt)
        self.assertEqual(m_thd_vt["precision"], "street")
        self.assertLess(m_thd_vt["lat"], 10.55)
        self.assertGreater(m_thd_vt["lon"], 107.00)

        # Trần Hưng Đạo in Sài Gòn / TP.HCM cũ must resolve inside core TP.HCM!
        m_thd_sg = gz.match_hotspot("Đường Trần Hưng Đạo, Sài Gòn ngập nặng giờ tan tầm")
        self.assertIsNotNone(m_thd_sg)
        self.assertEqual(m_thd_sg["precision"], "street")
        self.assertGreater(m_thd_sg["lat"], 10.70)
        self.assertLess(m_thd_sg["lon"], 106.75)

        # Lê Hồng Phong in Quận 10 must resolve in core TP.HCM, NOT jump 65 km to Vũng Tàu!
        m_lhp_q10 = gz.match_hotspot("Đường Lê Hồng Phong, Quận 10 ngập nặng")
        self.assertIsNotNone(m_lhp_q10)
        self.assertEqual(m_lhp_q10["precision"], "street")
        self.assertGreater(m_lhp_q10["lat"], 10.72)
        self.assertLess(m_lhp_q10["lon"], 106.72)

        # Lê Hồng Phong in Vũng Tàu must resolve in Vũng Tàu!
        m_lhp_vt = gz.match_hotspot("Đường Lê Hồng Phong, Vũng Tàu ngập nước")
        self.assertIsNotNone(m_lhp_vt)
        self.assertEqual(m_lhp_vt["precision"], "street")
        self.assertLess(m_lhp_vt["lat"], 10.50)
        self.assertGreater(m_lhp_vt["lon"], 107.00)

        # Xô Viết Nghệ Tĩnh in Vũng Tàu vs Bình Thạnh
        m_xvnt_vt = gz.match_hotspot("Đường Xô Viết Nghệ Tĩnh, Vũng Tàu ngập nặng")
        self.assertIsNotNone(m_xvnt_vt)
        self.assertEqual(m_xvnt_vt["precision"], "street")
        self.assertLess(m_xvnt_vt["lat"], 10.50)
        self.assertGreater(m_xvnt_vt["lon"], 107.00)

        # Cách Mạng Tháng 8 in Thuận An (Bình Dương cũ) must resolve in Bình Dương!
        m_cmt8_bd = gz.match_hotspot("Đoạn Cách Mạng Tháng 8, Thuận An, Bình Dương ngập sâu")
        self.assertIsNotNone(m_cmt8_bd)
        self.assertEqual(m_cmt8_bd["precision"], "street")
        self.assertGreater(m_cmt8_bd["lat"], 10.88)

    @unittest.skipUnless(LOCAL_OSM_INDEX.is_file(), "requires local OSM road index")
    @patch.dict(os.environ, {"RADINET_OSM_ROAD_INDEX": str(LOCAL_OSM_INDEX), "RADINET_NOMINATIM_SEARCH_URL": ""})
    def test_regional_simile_and_tp_dot_normalization(self):
        self.assertEqual(gz.match_hotspot("TPHCM như miền Tây mùa nước nổi khi triều cường đạt đỉnh")["precision"], "city")
        self.assertEqual(gz.match_hotspot("Triều cường tại TPHCM và Nam Bộ tiếp tục dâng cao")["precision"], "city")
        self.assertEqual(gz.match_hotspot("Nguyên nhân nhiều tuyến đường tại TP.Hồ Chí Minh ngập sâu")["precision"], "city")
        self.assertIsNone(gz.match_hotspot("Triều cường lên cao gây ngập lụt ở Nam Bộ"))


class VeracityRootCauseFixTests(unittest.TestCase):
    def test_non_flood_1975_festive_and_policy_guards(self):
        self.assertTrue(contains_spam_or_noise("Kỷ niệm 50 năm ngày Sài Gòn thất thủ 30/4/1975"))
        self.assertTrue(contains_spam_or_noise("Sài Gòn ngập tràn không khí Giáng sinh khắp phố phường"))
        self.assertTrue(is_policy_or_forecast_non_incident("Tái khởi động dự án chống ngập 10.000 tỷ đồng ở TPHCM"))
        self.assertTrue(is_policy_or_forecast_non_incident("Phòng CSGT cảnh báo 122 điểm ngập nước trên địa bàn TPHCM"))
        self.assertFalse(contains_spam_or_noise("Đường Phan Huy Ích ngập sâu hơn nửa mét, xe chết máy la liệt"))
        self.assertFalse(is_policy_or_forecast_non_incident("Đường Phan Huy Ích ngập sâu hơn nửa mét, xe chết máy la liệt"))

    def test_semantic_content_score_separates_real_vs_noise(self):
        old_url = vc_mod.AI_MICROSERVICE_URL
        try:
            vc_mod.AI_MICROSERVICE_URL = "offline://disabled"
            checker = vc_mod.VeracityChecker(enable_weather_check=False)
            real = checker.evaluate_content_ai({
                "id": "r1", "text": "Tối nay đường Phan Huy Ích TP.HCM ngập sâu hơn nửa mét, xe chết máy la liệt",
                "media_type": "video",
            })
            hist = checker.evaluate_content_ai({
                "id": "n1", "text": "Phim tư liệu 30/4/1975 ngày Sài Gòn thất thủ",
                "media_type": "video",
            })
            outside = checker.evaluate_content_ai({
                "id": "n2", "text": "Bangkok ngập sâu sau trận mưa lớn, nước ngập tới cổ #bangkok #thailand",
                "media_type": "video",
            })
            policy = checker.evaluate_content_ai({
                "id": "n3", "text": "TP.HCM dự kiến chi 140.000 tỷ cho dự án chống ngập đến 2030",
                "media_type": "text",
            })
            self.assertEqual(real["content_score"], 0.80)
            self.assertLessEqual(hist["content_score"], 0.20)
            self.assertLessEqual(outside["content_score"], 0.20)
            self.assertLessEqual(policy["content_score"], 0.40)

            # Verify production verify_event() integrates calibrated logistic regression cleanly
            ev_real = checker.verify_event({
                "id": "prod_real", "text": "Tối nay đường Phan Huy Ích TP.HCM ngập sâu hơn nửa mét, xe chết máy la liệt",
                "media_type": "video", "lat": 10.83, "lon": 106.64, "location": {"precision": "street"},
            })
            ev_hist = checker.verify_event({
                "id": "prod_hist", "text": "Phim tư liệu 30/4/1975 ngày Sài Gòn thất thủ",
                "media_type": "video", "lat": 10.78, "lon": 106.70, "location": {"precision": "city"},
            })
            ev_policy = checker.verify_event({
                "id": "prod_pol", "text": "Phòng CSGT cảnh báo 122 điểm ngập nước trên địa bàn TPHCM",
                "media_type": "text", "lat": 10.78, "lon": 106.70, "location": {"precision": "city"},
            })
            self.assertEqual(ev_real["veracity"]["scoring_model"], "calibrated_logistic_cv5_v2")
            self.assertEqual(ev_real["veracity"]["status"], "confirmed")
            self.assertEqual(ev_hist["veracity"]["status"], "rejected")
            self.assertEqual(ev_policy["veracity"]["status"], "rejected")
        finally:
            vc_mod.AI_MICROSERVICE_URL = old_url


if __name__ == "__main__":
    unittest.main()
