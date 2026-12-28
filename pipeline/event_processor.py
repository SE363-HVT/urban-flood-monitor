"""
pipeline/event_processor.py - Xử lý Sự kiện Ngập Lụt Đô thị Chuẩn Hóa
Làm sạch văn bản, phát hiện biểu hiện ngập lụt, phân loại mức độ nghiêm trọng
và định dạng sự kiện chuẩn hóa cho toàn hệ thống.
"""

import re
import json
import unicodedata
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
from urllib.parse import parse_qsl, urlencode, urlsplit

from core.gazetteer import match_hotspot, normalize_text


def report_url(value):
    """Remove tracking parameters while retaining IDs encoded in the query."""
    url = str(value or "").strip()
    try:
        parsed = urlsplit(url)
        query = [
            (key, item) for key, item in parse_qsl(parsed.query, keep_blank_values=True)
            if not key.lower().startswith("utm_") and key.lower() not in {"fbclid", "gclid"}
        ]
        return parsed._replace(query=urlencode(sorted(query)), fragment="").geturl()
    except ValueError:
        return url

BDS_SPAM_KEYWORDS = [
  "bán nhà",
  "nhà bán",
  "cần bán",
  "bán gấp",
  "gấp bán",
  "chính chủ gửi",
  "chính chủ bán",
  "hạ giá bán",
  "cắt lỗ",
  "chủ kẹt tiền",
  "chủ cần tiền",
  "chốt gấp",
  "chủ ngộp",
  "ngộp thở",
  "giảm sâu",
  "giá mới chỉ",
  "còn tl",
  "thương lượng",
  "giá bán:",
  "giá chỉ",
  "bán căn hộ",
  "căn hộ chung cư",
  "chung cư mini",
  "căn hộ mini",
  "bán chung cư",
  "mua nhà",
  "mua bán nhà đất",
  "tìm nhà",
  "cần mua nhà",
  "bán đất",
  "mua đất",
  "giá yêu thương",
  "giá tốt",
  "xe hơi tận nhà",
  "ô tô đỗ cửa",
  "ô tô vào tận nơi",
  "ô tô tận cửa",
  "buôn bán sầm uất",
  "kinh doanh sầm uất",
  "khu vực sầm uất",
  "xem thực tế",
  "đến xem thực tế",
  "liên hệ em",
  "nhanh tay liên hệ",
  "văn phòng trọn gói",
  "cho thuê văn phòng",
  "cho thuê căn hộ",
  "đầy đủ tiện nghi",
  "nội thất cơ bản",
  "tỷ tl",
  "tỉ tl",
  "t.ỷ",
  "tỷ t.l",
  "triệu/m2",
  "triệu/m²",
  "triệu/tháng",
  "chdv",
  "căn hộ dịch vụ",
  "tòa nhà",
  "nhà 2 mt",
  "nhà mt",
  "mặt tiền kinh doanh",
  "hẻm xe hơi",
  "hxh",
  "hxt",
  "hẻm thông",
  "sổ hồng",
  "sổ đỏ",
  "sổ riêng",
  "hoàn công",
  "pháp lý chuẩn",
  "công chứng ngay",
  "thổ cư",
  "đất nền",
  "biệt thự",
  "villa",
  "shophouse",
  "diện tích:",
  "dt:",
  "cn:",
  "kết cấu:",
  "ngang x dài",
  "kdc cao cấp",
  "cho thuê phòng",
  "phòng trọ",
  "tìm bạn ở ghép",
  "căn hộ for rent",
  "apartment",
  "môi giới",
  "hoa hồng",
  "liên hệ xem nhà",
  "zalo xem nhà",
  "pass phòng",
  "pass phòng",
  "nhượng phòng",
  "studio",
  "tách bếp",
  "ban công",
  "full nội thất",
  "xách vali",
  "máy giặt",
  "tủ lạnh",
  "nước nóng",
  "4k/kwh",
  "kwh",
  "điện:",
  "nước:",
  "hotline",
  "zalo",
  "cọc",
  "cho thuê",
  "ở ghép",
  "giá rẻ",
  "phòng trọ bình thạnh",
  "nhà trọ",
  "tiện ích:",
  "chi phí hàng tháng"
]

BDS_NEGATION_PHRASES = [
  "không ngập",
  "không bị ngập",
  "k ngập",
  "k bị ngập",
  "chưa bao giờ ngập",
  "cao ráo không ngập",
  "cam kết không ngập",
  "đoạn không ngập",
  "khu vực không ngập",
  "không lo ngập",
  "sạch sẽ không ngập",
  "đường cao không ngập",
  "vị trí cao không ngập",
  "bao ngập",
  "bao ngập nước",
  "bao test ngập",
  "hạn chế ngập",
  "hạn chế ngập nước",
  "ko ngập",
  "ko bị ngập",
  "không hề ngập",
  "chưa từng ngập",
  "đường không ngập",
  "đường ko ngập",
  "tuyệt đối không ngập",
  "cam kết ko ngập"
]

ADS_METAPHOR_PATTERNS = [
    "tràn ngập",
    "về tràn ngập",
    "màu mới về tràn ngập",
    "màu mới về",
    "phục vụ cho các tín đồ",
    "tín đồ nail",
    "tiệm nail",
    "làm móng",
    "nối mi",
    "ghé lên tay",
    "tiện ích ngập tràn",
    "ngập tràn ánh sáng",
    "studio ban công",
    "ban công thoáng mát",
    "vài bước chân đến vincom",
    "vài bước chân đến",
    "sát vincom",
    "ngay vincom",
  "ưu đãi ngập tràn",
  "ngập tràn ưu đãi",
  "ngập tràn niềm vui",
  "ngập tràn quà tặng",
  "quà tặng ngập tràn",
  "ngập tràn tiếng cười",
  "ngập tràn sắc hoa",
  "ngập tràn hạnh phúc",
  "ngập tràn sắc xuân",
  "deal ngập tràn",
  "sale ngập tràn",
  "ngập tràn voucher",
  "ngập tràn khuyến mãi",
  "ngập thịt",
  "ngập topping",
  "ngập phô mai",
  "sense city",
  "gigamall",
  "aeon mall",
  "tô tượng",
  "tranh cát",
  "đêm hội trung thu",
  "rước đèn",
  "trống hội",
  "minigame",
  "giveaway",
  "mua 1 tặng 1",
  "voucher giảm",
  "workshop",
  "khai trương rộn ràng",
  "ngập tràn ánh sáng",
  "ngập tràn niềm vui",
  "ngập tràn hạnh phúc",
  "ngập tràn tiếng cười",
  "ngập tràn yêu thương",
  "cửa sổ ngập tràn",
  "ban công siêu thoáng",
  "tiện ích ngập tràn",
  "ngập tràn tiện ích",
  "tiện ích xung quanh"
]

EDUCATION_SPAM_KEYWORDS = [
  "học từ vựng",
  "từ vựng tiếng anh",
  "trung tâm tiếng anh",
  "anh ngữ",
  "học tiếng anh",
  "thầy altaf",
  "khóa học",
  "lớp học",
  "tuyển sinh",
  "ielts",
  "toeic",
  "toefl",
  "gia sư",
  "du học",
  "học bổng",
  "trường học online",
  "buổi học",
  "học thử",
  "học viên",
  "giáo viên bản xứ",
  "trung tâm ngoại ngữ",
  "tiếng anh giao tiếp",
  "luyện thi",
  "đăng ký khóa học",
  "bài giảng",
  "giáo trình",
  "tieng anh",
  "english"
]

REPAIR_SHOP_KEYWORDS = [
  "tiệm sửa xe",
  "sửa xe",
  "sửa chữa xe",
  "thợ sửa xe",
  "chuyên sửa xe",
  "dịch vụ sửa xe",
  "sửa xe máy",
  "sửa xe lưu động",
  "vá xe lưu động",
  "vá xe",
  "vá vỏ",
  "thay ruột xe",
  "thay bugi",
  "cứu hộ sửa xe",
  "tiệm rửa xe",
  "rửa xe",
  "chăm sóc xe",
  "thay nhớt",
  "gara sửa xe",
  "garage sửa xe",
  "sửa khóa",
  "dịch vụ sửa chữa"
]

SPORTS_AND_LEISURE_KEYWORDS = [
  "sân cầu lông",
  "sân the b",
  "sân bóng",
  "kèo cầu lông",
  "đánh cầu",
  "vợt cầu lông",
  "trình độ: tby-tb",
  "trình độ:",
  "yếu+",
  "sẵn nữ",
  "tuyển mem",
  "vãng lai",
  "tìm bạn chơi",
  "giao lưu thể thao",
  "pickleball",
  "bida club"
]

PROJECT_AND_MACRO_KEYWORDS = [
  # Chỉ loại trừ tin chính trị, tuyên truyền, nghị quyết hành chính không chứa dữ liệu ngập/chống ngập thực tế
  "mệnh lệnh không được thay đổi",
  "bộ đội cụ hồ",
  "tin nội chính",
  "ctvn",
  "chinhtrivietnam",
  "tinnoichinh",
  "thutuongleminhhung",
  "phương án thiết kế cho dự án quỹ đất",
  "dự án quỹ đất",
  "chi hơn 142.340 tỷ",
  "6,5 triệu người dân"
]

NOISE_KEYWORDS = [
  "bangkok",
  "thái lan",
  "thailand",
  "australia",
  "vaycuoi",
  "cinnamon",
  "nutella",
  "cookie",
  "toán 4",
  "ronaldo",
  "asiancup"
]

FOREIGN_NOISE_WORDS = [
  "harga",
  "spesifikasi",
  "absen",
  "ngapake",
  "rika",
  "izle",
  "leyla",
  "cheesecake",
  "tarifi",
  "resep",
  "recipe",
  "baking",
  "ano pa",
  "inaantay",
  "fırında",
  "yaşanacaksa",
  "ayrılıklarr",
  "kesfet",
  "malzemeler"
]

CAR_SALES_SPAM_KEYWORDS = [
    "suzuki",
    "otocugiare",
    "ô tô cũ",
    "máy số zin",
    "không đâm đụng",
    "không tai nạn",
    "không ngập nước",
    "bao test ngập",
    "bao ngập nước",
    "bao test",
    "sàn ô tô",
    "xe lướt",
    "chạy chuẩn km",
    "chuẩn odo",
    "auto sài gòn",
    "xe đẹp máy êm",
    "vào thẳng vấn đề để khỏi mất thời gian",
    "chính chủ bán xe",
    "thu mua xe cũ",
    "salon ô tô",
    "chính chủ cần bán xe",
    "xe một đời chủ",
    "keo chỉ zin"
]

BEAUTY_AND_SALON_KEYWORDS = [
    "nail",
    "làm móng",
    "nối mi",
    "tiệm nail",
    "mẫu móng",
    "ghé lên tay",
    "chăm sóc móng",
    "phun xăm",
    "spa làm đẹp",
    "tín đồ làm đẹp",
    "tín đồ nail"
]

ROUTINE_CIVIL_PETITIONS = [
    "chuẩn bị nâng cấp hẻm",
    "nâng hẻm lên",
    "nâng cấp hẻm",
    "lấn chiếm lòng lề đường",
    "lấn hết lòng lề đường",
    "để bảng hiệu",
    "nối dây điện",
    "nắp hố ga thoát nước mưa bị hỏng đã hơn một năm",
    "nắp hố ga bị hỏng",
    "nắp cống bị hỏng",
    "vỡ nắp hố ga",
    "hỏng nắp hố ga",
    "tiềm ẩn nguy hiểm cho người đi đường"
]

HIGH_SEVERITY_KEYWORDS = [
  "ngập sâu",
  "lút bánh",
  "ngập lút",
  "chết máy",
  "tràn vào nhà",
  "ngập tràn vào nhà",
  "cuốn trôi",
  "tê liệt",
  "nước xiết",
  "chảy xiết",
  "ngập nửa xe",
  "bơi thuyền",
  "thất thủ",
  "thành sông",
  "hóa sông",
  "như sông",
  "biển nước",
  "trong biển nước",
  "thành biển",
  "chìm trong biển",
  "chèo xuồng",
  "bơi xuồng",
  "lênh láng nước",
  "mênh mông nước",
  "ngập tới háng",
  "ngập tới bụng",
  "ngập nửa người",
  "ngập lút đầu",
  "chết máy hàng loạt",
  "dắt bộ xe",
  "xe chết máy",
  "cháy bugi",
  "nước vào pô",
  "nước vô bô",
  "ngập nửa mét",
  "ngập 1 mét",
  "ngập tới đầu gối",
  "ngập đến đầu gối",
  "ngập tới gối",
  "nước ngập tới gối",
  "ngập hơn nửa bánh xe",
  "ngập lút máy",
  "sóng đánh té xe",
  "sóng nước đánh mạnh"
]

MEDIUM_SEVERITY_KEYWORDS = [
  "ngập úng",
  "ngập nặng",
  "ngập đường",
  "ngập nước",
  "nước ngập",
  "mưa ngập",
  "ngập lụt",
  "triều cường dâng",
  "triều cường ngập",
  "nước tràn",
  "bì bõm",
  "lội nước",
  "dắt bộ",
  "nước dâng cao",
  "ngập nhẹ",
  "rút chậm",
  "đọng nước",
  "khó đi lại do ngập",
  "ngập bánh xe",
  "ngập xe",
  "xe ngập",
  "nước dâng ngập",
  "ngập lối đi",
  "ngập nửa bánh xe",
  "nửa bánh xe",
  "ngập bánh",
  "đường ngập",
  "nước tràn qua đường"
]

VIETNAMESE_DIACRITICS = set(["ó", "ư", "ữ", "ê", "ứ", "ế", "ự", "é", "ớ", "ồ", "ũ", "ỉ", "ĩ", "ằ", "ọ", "ử", "ổ", "ể", "ắ", "ẵ", "ẫ", "ủ", "ụ", "í", "ầ", "ỏ", "ỷ", "ờ", "ô", "ỵ", "ú", "ộ", "ở", "â", "ỡ", "ạ", "ề", "đ", "ẳ", "á", "ệ", "õ", "ả", "à", "ò", "ố", "ặ", "ù", "ợ", "ẻ", "ẩ", "ý", "ỳ", "ã", "è", "ă", "ấ", "ỗ", "ậ", "ễ", "ì", "ỹ", "ị", "ẽ", "ừ", "ơ", "ẹ"])

def is_valid_vietnamese_content(text: str) -> bool:
    text_lower = text.lower()
    if any(fw in text_lower for fw in FOREIGN_NOISE_WORDS):
        return False
    return any(ch in VIETNAMESE_DIACRITICS for ch in text_lower)



BDS_REGEX_PATTERNS = [
    re.compile(r'\b\d+\s*tr\s+(?:suzuki|kia|hyundai|toyota|honda|mazda|ford|mitsubishi|vinfast|xl7|vios|accent|innova)\b', re.IGNORECASE),
    re.compile(r'\b(?:máy số zin|keo chỉ zin|không đâm đụng|không ngập nước)\b', re.IGNORECASE),
    re.compile(r'\b(?:vài bước chân đến|bước chân ra|ngay vincom|sát vincom)\b', re.IGNORECASE),
    re.compile(r'\b(?:chỉ nhỉnh|nhỉnh)\s+\d+[\d.,]*\s*(?:tỷ|tỉ)\b', re.IGNORECASE),
    re.compile(r'\b(?:giá|chỉ|tầm|tài chính|ngân sách)\s*(?::|\s)\s*(?:từ\s+)?\d+[\d.,]*\s*(?:tỷ|tỉ|triệu|tr)\b', re.IGNORECASE),
    re.compile(r'\b\d+[\d.,]*\s*(?:tỷ|tỉ)\s*(?:tl|thương lượng)?\s*(?:mua|bán|thuê|cho thuê)\b', re.IGNORECASE),
    re.compile(r'\b(?:mua|bán|thuê|cho thuê)\s+(?:nhà|đất|căn hộ|phòng|chung cư)\b', re.IGNORECASE),
    re.compile(r'\b\d+\s*(?:lầu|phòng ngủ|pn)\b', re.IGNORECASE),
    re.compile(r'\b\d+m\s*x\s*\d+m\b', re.IGNORECASE),
    re.compile(r'\b\d+x\d+m\b', re.IGNORECASE),
    re.compile(r'\bhẻm\s+\d+m\b', re.IGNORECASE),
    re.compile(r'\b(?:xe hơi|ô tô)\s+(?:tận nhà|đỗ cửa|vào tận nơi)\b', re.IGNORECASE),
    re.compile(r'\b(?:lh|zalo|hotline|sđt|phone)\s*(?:zalo)?\s*[:\s]?\s*\d{8,12}\b', re.IGNORECASE),
    re.compile(r'\bib\s+\d{8,12}\b', re.IGNORECASE),
]

HISTORICAL_AND_FESTIVE_NOISE_KEYWORDS = [
    # Historical 1975 "Sài Gòn thất thủ" & non-flood historical/archive topics
    "30/4/1975", "30.4.1975", "30 tháng 4 năm 1975", "29 tháng 4 năm 1975",
    "tháng 4/1975", "tháng 5/1975", "trước 1975", "sau 1975", "năm 1975",
    "fall of saigon", "vnch", "quân lực việt nam cộng hòa", "chánh quyền quốc gia",
    "đại sứ quán hoa kỳ", "thực tập sinh 1975", "phước long thất thủ",
    # Festive / holiday / food / metaphor "ngập tràn" / "tràn ngập" non-flood posts
    "ngập tràn không khí", "ngập không khí", "không khí giáng sinh", "sắc giáng sinh",
    "không khí noel", "giáng sinh ngập tràn", "sắc xuân tràn ngập", "không khí mùa xuân",
    "không khí tết trung thu", "không khí halloween", "cờ đỏ sao vàng tràn ngập",
    "ngập tràn cây xanh", "tràn ngập hương thơm", "nhân ngập tràn", "tràn ngập tinh tế",
    "ngập kèo", "rút căm vô vỏ", "ngập rác",
    # Entertainment / movie trailer / sewer-cleaning / flood-door ads / civil tips
    "trailer phim", "ra mắt trailer", "cầu cạn vành đai 3", "trước ngày thông xe",
    "thông nghẹt cống", "thông nghẹt bồn cầu", "rút hầm cầu",
    "cửa chống ngập", "triển lãm", "bí kíp để xe không chết máy",
    "bánh tráng gói ram", "cứu cánh cho dân sài gòn mùa ngập",
]

POLICY_OR_FORECAST_CUES = [
    "dự án chống ngập", "siêu dự án chống ngập", "siêu dự án 10.000", "10.000 tỷ", "10.000 tỉ",
    "140.000 tỷ", "140.000 tỉ", "142.000 tỷ", "142.000 tỉ", "quỹ đất thanh toán",
    "tái cấp vốn", "tháo gỡ nút thắt", 'tháo gỡ "nút thắt"', "tái khởi động dự án",
    "khởi động lại dự án", "sắp vận hành dự án", "sắp về đích", "bài toán thoát ngập",
    "lên kế hoạch xóa sổ", "cách nào 'xóa sổ'", "cách nào xóa sổ",
    "cảnh báo 122 điểm", "danh sách 122 điểm", "122 điểm có nguy cơ ngập", "122 điểm ngập",
    "159 điểm ngập", "tra cứu 159 điểm", "3 bí kíp đường về nhà",
    "dự báo đỉnh triều", "đỉnh triều dự báo", "dự báo triều cường", "dự báo thời tiết",
    "được dự báo", "dự báo mưa", "dự báo tp. hồ chí minh", "bản tin cảnh báo triều cường",
    "cảnh báo triều cường trên sông", "cảnh báo triều cường lên cao", "nhận định của chúng tôi",
]

ACTIVE_OBSERVED_INCIDENT_CUES = [
    "ngay lúc này", "đang ngập sâu", "hiện đang ngập", "xe chết máy la liệt",
    "chết máy hàng loạt", "tràn vào nhà dân", "nước tràn vào hàng trăm nhà",
    "lội nước về nhà", "bì bõm lội nước", "ngập hơn 1m", "ngập tới 1 mét",
    "ngập sâu hơn 1 mét", "ngập ngang yên xe", "nhiều phương tiện chết máy",
    "nhiều xe chết máy", "vẫn ngập sâu", "đã xảy ra ngập", "chìm trong biển nước",
]


def is_policy_or_forecast_non_incident(text: str) -> bool:
    """
    Phân biệt bài tin chính sách/dự án chống ngập, danh sách tĩnh 122/159 điểm hoặc
    bản tin dự báo tương lai (không phải sự cố ngập đang diễn ra tại hiện trường).
    """
    if not text:
        return False
    tl = unicodedata.normalize("NFC", text).lower()
    if any(k in tl for k in POLICY_OR_FORECAST_CUES):
        # Boilerplate "cảnh báo 122 điểm" / "dự án 10.000 tỷ" / "dự báo đỉnh triều" luôn là non-incident
        strong_static = (
            "122 điểm", "159 điểm", "10.000 tỷ", "10.000 tỉ", "140.000 tỷ", "142.000 tỷ",
            "dự báo đỉnh triều", "đỉnh triều dự báo", "dự báo thời tiết", "được dự báo",
            "tái khởi động dự án", "khởi động lại dự án", "tái cấp vốn", "sắp vận hành",
            "lên kế hoạch xóa sổ", "bài toán thoát ngập", "3 bí kíp", "quỹ đất thanh toán",
            "bản tin cảnh báo", "dự báo tp. hồ chí minh",
        )
        if any(sk in tl for sk in strong_static):
            return True
        if not any(ak in tl for ak in ACTIVE_OBSERVED_INCIDENT_CUES):
            return True
    return False


def contains_spam_or_noise(text: str) -> bool:
    text_lower = text.lower()
    if any(k in text_lower for k in HISTORICAL_AND_FESTIVE_NOISE_KEYWORDS):
        return True
    if any(p.search(text_lower) for p in BDS_REGEX_PATTERNS):
        return True
    if any(k in text_lower for k in BDS_SPAM_KEYWORDS):
        return True
    if any(k in text_lower for k in BDS_NEGATION_PHRASES):
        return True
    if any(k in text_lower for k in ADS_METAPHOR_PATTERNS):
        return True
    if any(k in text_lower for k in CAR_SALES_SPAM_KEYWORDS):
        return True
    if any(k in text_lower for k in BEAUTY_AND_SALON_KEYWORDS):
        return True
    if any(k in text_lower for k in ROUTINE_CIVIL_PETITIONS):
        return True
    if any(k in text_lower for k in EDUCATION_SPAM_KEYWORDS):
        return True
    if any(k in text_lower for k in REPAIR_SHOP_KEYWORDS):
        return True
    if any(k in text_lower for k in SPORTS_AND_LEISURE_KEYWORDS):
        return True
    if any(k in text_lower for k in PROJECT_AND_MACRO_KEYWORDS):
        return True
    if any(k in text_lower for k in NOISE_KEYWORDS):
        return True
    return False


def clean_stream_text(raw_text: str) -> Optional[str]:
    """Làm sạch văn bản đầu vào và loại bỏ mọi nguồn tin rác / BĐS."""
    if not raw_text:
        return None
    text = unicodedata.normalize('NFC', raw_text).strip()
    if len(text) < 12:
        return None
    if not is_valid_vietnamese_content(text):
        return None
    if contains_spam_or_noise(text):
        return None
    text = re.sub(r'\s+', ' ', text)
    return text


# Waiting for flood water to recede is different from observing a cleared road.
_WAIT_FOR_WATER = re.compile(r"\b(?:chờ|đợi)(?:\s+cho)?\s+nước\s+rút\b")
_OBSERVED_TIDE = re.compile(
    r"\b(?:bì bõm|tràn (?:qua )?vào nhà|lội nước|ngập (?:sâu|nặng|lênh láng))\b"
)
_FUTURE_TIDE = re.compile(r"\b(?:sẽ|dự báo|có thể|nguy cơ|dự kiến|đề phòng|khả năng)\b")


def analyze_severity_heuristic(text: str) -> Optional[Dict[str, Any]]:
    """
    Phân tích mức độ nghiêm trọng và trích xuất thực thể biểu hiện ngập lụt.
    QUAN TRỌNG: Nếu văn bản KHÔNG chứa bất kỳ từ khóa ngập lụt thực tế nào,
    hàm sẽ trả về None (TUYỆT ĐỐI KHÔNG mặc định gán 'có ngập nước').
    """
    clean_text = normalize_text(text)
    lower_raw = text.lower()

    # 0. Dự án / Công trình thủy lợi & giải pháp chống ngập (Theo chuẩn BI_QUYET_GAN_NHAN_VA_AUDIT_DATASET_ASTE.md)
    anti_flood_projects = ["dự án 10.000", "dự án ngăn triều", "dự án chống ngập", "công trình chống ngập", "cống ngăn triều", "hồ điều tiết", "trạm bơm chống ngập", "kênh tham lương", "cống kiểm soát triều"]
    if any(p in lower_raw for p in anti_flood_projects):
        if any(w in lower_raw for w in ["kỳ vọng hết ngập", "giải quyết ngập", "chống ngập triệt để", "hết ngập", "khánh thành", "về đích", "hoàn thành", "sắp hoàn thành"]):
            return {
                "opinion": "kỳ vọng hết ngập / giải quyết ngập",
                "sentiment": "positive",
                "polarity": "POS",
                "severity_level": "low",
                "weight": 2.5
            }
        elif any(w in lower_raw for w in ["sẽ vận hành", "dự kiến vận hành", "chuẩn bị vận hành", "tiến độ", "khởi công", "bàn giao"]):
            return {
                "opinion": "kế hoạch vận hành dự án chống ngập",
                "sentiment": "neutral",
                "polarity": "NEU",
                "severity_level": "medium",
                "weight": 2.0
            }

    # 1. Phát hiện trạng thái TÍCH CỰC (Nước rút, khô ráo, thông thoáng, hết ngập)
    pos_keywords = [
        "nước đã rút", "nước rút", "đã rút hết", "khô ráo", "thông thoáng",
        "hết ngập", "xe cộ lưu thông bình thường", "nước rút dần", "không còn ngập"
    ]
    recovery_text = _WAIT_FOR_WATER.sub(" ", lower_raw)
    if any(pk in recovery_text for pk in pos_keywords):
        return {
            "opinion": "nước đã rút / thông thoáng",
            "sentiment": "positive",
            "polarity": "POS",
            "severity_level": "low",
            "weight": 1.0
        }

    # 2. Phát hiện trạng thái TRUNG TÍNH (Dự báo, cảnh báo trước triều cường/mưa)
    neu_keywords = [
        "dự báo triều cường", "cảnh báo triều cường", "dự báo ngập",
        "cảnh báo ngập", "có thể gây ngập", "triều cường đạt đỉnh", "khả năng ngập"
    ]
    if ("triều cường đạt đỉnh" in lower_raw and _OBSERVED_TIDE.search(lower_raw)
            and not _FUTURE_TIDE.search(lower_raw)):
        return {
            "opinion": "ngập do triều cường", "sentiment": "negative",
            "polarity": "NEG", "severity_level": "high", "weight": 3.0,
        }
    if any(nk in lower_raw for nk in neu_keywords) and not any(hk in clean_text for hk in HIGH_SEVERITY_KEYWORDS):
        return {
            "opinion": "dự báo triều cường",
            "sentiment": "neutral",
            "polarity": "NEU",
            "severity_level": "medium",
            "weight": 1.5
        }

    # 3. Sự cố nghẹt cống / hố ga trào ngược gây ngập thực tế
    sewer_flood_keywords = [
        "cống trào ngược", "hố ga trào", "nghẹt cống gây ngập", "nghẹt cống dẫn đến ngập",
        "tắc cống ngập", "cống không thoát kịp", "trào ngược nước ngập", "nước thải trào ngược",
        "ngập do nghẹt cống", "nghẹt cống tràn nước"
    ]
    for sk in sewer_flood_keywords:
        if sk in lower_raw:
            return {
                "opinion": "cống nghẹt trào nước",
                "sentiment": "negative",
                "polarity": "NEG",
                "severity_level": "medium",
                "weight": 2.2
            }

    # 4. Ngập nghiêm trọng (HIGH SEVERITY)
    for kw in HIGH_SEVERITY_KEYWORDS:
        if kw in clean_text:
            return {
                "opinion": kw,
                "sentiment": "negative",
                "polarity": "NEG",
                "severity_level": "high",
                "weight": 3.0
            }

    # 5. Ngập trung bình (MEDIUM SEVERITY)
    for kw in MEDIUM_SEVERITY_KEYWORDS:
        if kw in clean_text:
            return {
                "opinion": kw,
                "sentiment": "negative",
                "polarity": "NEG",
                "severity_level": "medium",
                "weight": 2.0
            }

    # 6. Ngập do mưa hoặc triều cường nói chung
    has_flood = any(k in clean_text for k in ("ngập", "ngap", "triều cường", "trieucuong", "trieu cuong", "nước dâng", "nuoc dang", "thất thủ", "thatthu", "that thu", "bì bõm", "lội nước", "dắt bộ", "chết máy", "chet may"))

    if has_flood:
        if any(k in clean_text for k in ("triều cường", "trieucuong", "trieu cuong")):
            opinion_word = "triều cường dâng"
            sev = "medium"
            wt = 1.8
        elif any(k in clean_text for k in ("mưa", "mua")):
            opinion_word = "mưa lớn ngập đường"
            sev = "medium"
            wt = 1.8
        else:
            opinion_word = "ngập úng cục bộ"
            sev = "low"
            wt = 1.2

        return {
            "opinion": opinion_word,
            "sentiment": "negative",
            "polarity": "NEG",
            "severity_level": sev,
            "weight": wt
        }

    return None


def format_relative_time(create_timestamp: Optional[int], reference_timestamp: Optional[int] = None) -> str:
    """Định dạng thời gian tương đối."""
    if not create_timestamp:
        return "Gần đây"
    ref = reference_timestamp or int(datetime.now().timestamp())
    diff_sec = max(0, ref - create_timestamp)
    if diff_sec < 60:
        return "vừa xong"
    elif diff_sec < 3600:
        return f"{diff_sec // 60} phút trước"
    elif diff_sec < 86400:
        h = diff_sec // 3600
        m = (diff_sec % 3600) // 60
        return f"{h} giờ {m} phút trước" if m > 0 else f"{h} giờ trước"
    else:
        return f"{diff_sec // 86400} ngày trước"


def process_tiktok_item(item: Dict[str, Any], reference_time: Optional[int] = None) -> Optional[Dict[str, Any]]:
    """Chuẩn hóa bài đăng TikTok, lọc spam và kiểm tra ngập lụt nghiêm ngặt."""
    raw_text = item.get("text", "") or item.get("desc", "") or item.get("title", "")

    cleaned_text = clean_stream_text(raw_text)
    if not cleaned_text:
        return None

    # BẮT BUỘC: Phải có biểu hiện ngập lụt thực tế
    analysis = analyze_severity_heuristic(cleaned_text)
    if not analysis:
        return None

    hotspot = match_hotspot(cleaned_text)
    if not hotspot:
        return None

    create_time = item.get("createTime") or item.get("create_time", 0)
    author_info = item.get("authorMeta", {})
    author_name = author_info.get("name") or author_info.get("nickName") or item.get("author", "Người dùng TikTok")

    video_url = item.get("webVideoUrl", "")
    if not video_url:
        video_url = f"https://www.tiktok.com/@{author_name}/video/{item.get('id')}"

    event = {
        "id": str(item.get("id")),
        "platform": item.get("platform", "tiktok"),
        "media_type": "video",
        "author": author_name,
        "text": cleaned_text,
        "create_time": create_time,
        "created_at_iso": item.get("createTimeISO") or (datetime.fromtimestamp(create_time, timezone.utc).isoformat() if create_time else ""),
        "relative_time": format_relative_time(create_time, reference_time),
        "location": {
            "street": hotspot.get("street") or (hotspot["display_name"] if hotspot.get("priority", 3) >= 3 else ""),
            "display_name": hotspot.get("display_name", ""),
            "ward": hotspot["ward"],
            "administrative_unit": hotspot.get("ward", ""),
            "district": hotspot.get("district", ""),
            "region": hotspot.get("region", "TPHCM"),
            "lat": hotspot["lat"],
            "lon": hotspot["lon"],
            "heat_points": hotspot.get("heat_points", [[hotspot["lat"], hotspot["lon"]]]),
            "priority": hotspot.get("priority", 3),
            "type": hotspot["type"],
            "cause": hotspot.get("cause", "rain"),
            "cause_label": hotspot.get("cause_label", "Mưa lớn, nước không thoát kịp"),
            "source": hotspot.get("source", "seed"),
            "coordinate_source": hotspot.get("coordinate_source") or hotspot.get("source"),
            "precision": hotspot.get("precision"),
            "coordinate_kind": hotspot.get("coordinate_kind"),
            "resolution_reason": hotspot.get("resolution_reason"),
        },
        "aspect": hotspot["display_name"],
        "opinion": analysis["opinion"],
        "sentiment": analysis["sentiment"],
        "polarity": analysis.get("polarity", "NEG"),
        "severity": analysis["severity_level"],
        "weight": analysis["weight"],
        "triplets": [{
            "aspect": hotspot["display_name"],
            "opinion": analysis["opinion"],
            "polarity": analysis.get("polarity", "NEG"),
            "confidence": 0.88
        }],
        "url": video_url
    }

    return event
