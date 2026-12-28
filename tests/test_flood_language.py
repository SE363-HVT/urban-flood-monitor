import unittest

from core.gazetteer import match_all_hotspots
from pipeline.incident_score import incident_score


class FloodLanguageTests(unittest.TestCase):
    def test_advisory_and_current_disruption(self):
        for text in ("Còn ngập không anh?", "Cảnh báo ngập sâu ở TP.HCM",
                     "Dự báo mưa lớn khiến nhiều tuyến đường chìm trong nước",
                     "Kế hoạch giải quyết ngập tại quận 7"):
            with self.subTest(text=text):
                self.assertLessEqual(incident_score(text)[0], .45)
        for text in ("Giờ tan tầm mưa lớn gây ngập, ùn tắc kéo dài",
                     "Triều cường, người dân dùng thuyền đi lại"):
            self.assertGreater(incident_score(text)[0], .45)

    def test_compact_city_tags_never_infer_street(self):
        for tag in ("#sàigòn", "#mualontphcm", "#saigonngapnuoc"):
            self.assertEqual(match_all_hotspots("Mưa ngập đường" + tag, 1)[0]["precision"], "city")
        for tag in ("#saigonshop", "#ngapnuocsaigonfood", "#mualontphcm #hanoi"):
            self.assertFalse(match_all_hotspots("Mưa ngập " + tag, 1))

    def test_figurative_and_unrelated_text(self):
        for text in ("Bánh mì ngập nhân", "Đồ đẹp ngập tràn phố", "Ngập trong show diễn",
                     "TP.HCM thất thủ vì đông người", "Không khí Tết ngập tràn"):
            with self.subTest(text=text):
                self.assertLessEqual(incident_score(text)[0], .45)

    def test_real_water_and_multiple_clauses(self):
        for text in ("Nước ngập tràn vào nhà", "Bánh mì ngập nhân. Đường trước tiệm đang ngập sâu.",
                     "Mưa lớn, nhiều đường ngập sâu. Cần giải pháp chống ngập.",
                     "Triều cường, người dân bì bõm lội nước, loay hoay chống ngập",
                     "Sài Gòn lại ngập, chuyên gia nhận xét mưa đến trễ so với dự báo"):
            with self.subTest(text=text):
                self.assertGreater(incident_score(text)[0], .45)

    def test_projections_and_questions(self):
        for text in ("Nguy cơ lũ lụt tại TP HCM cao hơn", "Sẽ ngập sâu do mưa lớn",
                     "Dự báo mưa lớn, có thể ngập sâu, cần chống ngập",
                     "Đầu tư công trình chống ngập", "Đường này có ngập không?",
                     "Nếu mưa lớn thì đường sẽ ngập so với dự báo"):
            with self.subTest(text=text):
                self.assertLessEqual(incident_score(text)[0], .45)

    def test_former_neighbourhood_and_street(self):
        for text in ("Thảo Điền ngập sâu", "Đường khu Thảo Điền ngập do triều cường",
                     "Mọi người lội nước ở Thảo Điền"):
            spot = match_all_hotspots(text, 1)[0]
            self.assertEqual((spot["precision"], spot["ward"]), ("ward", "Phường An Khánh"))
        self.assertEqual(match_all_hotspots("Đường Thảo Điền ngập sâu", 1)[0]["precision"], "street")
        self.assertFalse(match_all_hotspots("Đường Bạch Đằng ngập #haiphongnews"))
