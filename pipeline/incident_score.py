"""Text evidence shared across the API and verifier, independent of ASTE extraction."""

import re
import unicodedata
from datetime import date, datetime, timedelta, timezone

from core.gazetteer import mentions_outside_service_area
from pipeline.event_processor import (
    analyze_severity_heuristic, contains_spam_or_noise, is_policy_or_forecast_non_incident,
)

_STRONG_CUES = (
    "chết máy", "lút bánh", "dắt bộ", "bì bõm", "ngập sâu",
    "ngập nặng", "thành sông", "biển nước", "tràn vào nhà", "ngập nửa mét",
)


# Only compare explicit recording/update dates with a known publication date.
# A year in a project description or a date in an unrelated clause is not enough.
_CLIP_DATE = re.compile(
    r"\b(?:video|clip|hình ảnh)\s+(?:(?:được )?(?:quay|ghi lại|cập nhật)\s+)?"
    r"(?:(?:vào )?lúc\s+\d{1,2}[:h]\d{0,2}p?\s+)?(?:ngày\s+)?"
    r"(\d{1,2})[./-](\d{1,2})[./-](20\d{2})\b"
)
_LOCAL_TIME = timezone(timedelta(hours=7))


def _stale_clip(text, published_at):
    matches = _CLIP_DATE.findall(text)
    if not matches or not published_at:
        return False
    try:
        posted = datetime.fromtimestamp(float(published_at), _LOCAL_TIME).date()
        latest = max(date(int(y), int(m), int(d)) for d, m, y in matches)
    except (OSError, OverflowError, TypeError, ValueError):
        return False
    # Tolerate an overnight post. Do not infer recency from the clock during replay.
    return (posted - latest).days > 1


_NON_EVENT = re.compile(
    r"\b(?:danh sách (?:các )?(?:tuyến|đoạn) đường|tuyến đường (?:hay|thường) ngập|"
    r"giải pháp (?:xử lý|chống|giảm) [^\n.]{0,30}ngập|ngập tràn (?:âm thanh|niềm vui|hạnh phúc)|"
    r"buffet ngập|ngập (?:hải sản|quà tặng))\b"
)
_FORECAST = re.compile(
    r"\b(?:đề phòng ngập|nguy cơ ngập|có thể (?:gây )?(?:mưa|ngập)|"
    r"(?:hai|ba|[1-9]) ngày (?:tới|cuối tuần này)|sẽ (?:đạt đỉnh|gây ngập|ngập)|"
    r"có khả năng (?:đạt|vượt)|dự báo [^\n.]{0,50}ngập|"
    r"(?:có thể|dự kiến|nguy cơ|sẽ) [^\n.]{0,45}(?:ngập|phải lội nước))\b"
)
_OBSERVED = re.compile(r"\b(?:hiện đang ngập|đã xảy ra ngập|vẫn ngập|đang ngập|ghi nhận ngập)\b")
_IMPACT = re.compile(
    r"\b(?:ngập lênh láng|lênh láng nước|bì bõm|tràn (?:qua )?vào nhà|"
    r"(?:phải|đang) lội nước|lội nước (?:về nhà|đi làm|giao hàng)|"
    r"(?:xe|phương tiện) (?:bị )?tắt máy|tắt máy (?:phải )?dẫn bộ)\b"
)


_GENERAL = re.compile(
    r"\b(?:mỗi khi|mỗi lần|thường xuyên ngập|thường (?:bị )?ngập|hay bị ngập|"
    r"ngập (?:sâu )?khi (?:mưa|triều)|(?:không|ko|khỏi) (?:còn )?(?:phải )?lo ngập|"
    r"từng (?:là|bị) [^.]{0,60}ngập|những (?:tuyến )?đường dễ ngập)\b"
)
_PRESENT = re.compile(
    r"\b(?:(?:hiện|đang|vẫn|vừa|đã|bị) ngập(?: nước| sâu| nặng| úng)?|"
    r"gây ngập nước (?:nhà|đường)|nước chảy xiết|ngập nước (?:lênh|láng) láng)\b"
)
# A completed observation can coexist with an outlook for later in the day.
# The observation itself must describe flooding, not just predict it.
_REPORT = re.compile(
    r"\b(?:(?:mưa|triều cường)[^.!?;]{0,70}khiến [^.!?;]{0,65}(?:bị )?ngập|"
    r"(?:nhiều (?:tuyến )?đường|đường [^,;.!?]{2,45}) [^,;.!?]{0,24}ngập (?:sau mưa|gần lút|lút bánh)|"
    r"(?:hiện|đang|vẫn) ngập (?:sâu|nặng|nước))\b"
)
_MODAL = re.compile(
    r"\b(?:sắp|sẽ|nếu|dự báo|có thể|nguy cơ|dự kiến|đề phòng|có khả năng|"
    r"không|chưa xảy ra|từng|có nguy cơ|không còn|giả sử)\b"
)
_DRY = re.compile(r"\b(?:khô ráo|không (?:bị )?ngập|hết ngập|nước đã rút)\b")



# Weak words such as "tràn" and "thất thủ" also occur in unrelated posts.
# Keep a genuine observation elsewhere in the same post.
_WATER_CONTEXT = re.compile(
    r"\b(?:mưa|triều cường|nước (?:dâng|lên|ngập|tràn|rút)|lũ|lụt|"
    r"ngập (?:sâu|nặng|nước|úng|đường|nhà)|lội nước|lút bánh|biển nước)\b"
)
_FIGURATIVE = re.compile(
    r"\b(?:ngập (?:tràn|ngụa|nhân|răng|kệ|quà|sắc|ánh sáng|trong (?:show|việc|hoa|niềm))|"
    r"tràn ngập|ngập (?:cảm xúc|hạnh phúc|niềm vui|nỗi nhớ)|ngập [^.!?]{0,16}nước mắt)\b"
)
_NON_REPORT = re.compile(
    r"\b(?:chống ngập|dự án [^.!?]{0,45}ngập|cứ mưa là ngập|"
    r"nguy cơ [^.!?]{0,65}(?:lụt|ngập)|có (?:bị )?ngập (?:không|ko|k|kg)|"
    r"(?:bao giờ|khi nào) [^.!?]{0,35}hết ngập)\b"
)
_FORECAST_COMMENT = re.compile(
    r"\b(?:lại|đã|đang|vẫn) ngập\b[^.!?]{0,100}\b(?:so với|khác với) dự báo\b"
)


def _non_flood_context(prose):
    if _WATER_CONTEXT.search(prose):
        return False
    if _FIGURATIVE.search(prose):
        return True
    if re.search(r"\b(?:ngập|lội|lút|thành sông|hóa sông|hoá sông)\b", prose):
        # A capitalized person's name can be the subject of a verb.
        return bool(re.search(r"\bngập (?:vô cùng|rất|đã) (?:thán phục|vui|cảm động|nói|chia sẻ|cho biết)\b", prose))
    return bool(re.search(r"\b(?:thất thủ|tràn)\b", prose))

def _has_current_report(text):
    text = re.sub(r"\btp\.\s*", "tp ", text)
    for clause in re.split(r"[!?;\n]+|(?<!\btp)\.(?=\s)", text):
        if _MODAL.search(clause) or _GENERAL.search(clause):
            continue
        if _REPORT.search(clause):
            return True
    return False


_INFORMATIONAL = re.compile(
    r"\b(?:(?:còn|có) ngập (?:không|chưa)|bao giờ .{0,45}hết .{0,16}ngập|"
    r"ngập (?:lụt )?sắp tới|ngập.{0,50}vào ngày nào|"
    r"(?:cảnh báo|lo|dễ) ngập|khuyến cáo an toàn|"
    r"top (?:những|các).{0,30}đường ngập|kế hoạch (?:giải quyết|xử lý) ngập|"
    r"rốn ngập.{0,60}đầu tư|(?:chi|đầu tư).{0,65}rốn ngập|"
    r"(?:để|mời).{0,35}cập nhật các (?:đoạn|tuyến) đường|"
    r"mùa mưa ngập.{0,50}(?:quán|nhà hàng)|ngày càng ngập)\b"
)
_FLOOD_EFFECT = re.compile(
    r"\b(?:dùng thuyền đi lại|chèo (?:được )?(?:xuồng|thuyền)|"
    r"triều cường (?:tấn công|tràn vào) nhà dân|"
    r"đường(?: phố)?.{0,35} (?:chìm trong nước|thành ['‘“\"]?sông)|"
    r"ngập.{0,25}(?:ùn tắc|lội nước)|ngập ngay lúc này)\b"
)


def incident_score(text: str, *, published_at=None, precision=None) -> tuple[float, str]:
    """Use the calibrated text fallback scale. A URL alone is not evidence of flooding."""
    text = unicodedata.normalize("NFC", str(text or ""))
    lower = " ".join(text.lower().split())
    if contains_spam_or_noise(text):
        return 0.15, "noise"
    if mentions_outside_service_area(text):
        return 0.15, "outside"
    if _stale_clip(lower, published_at):
        return 0.15, "stale_clip"
    prose = re.sub(r"#\w+", " ", lower)
    if _INFORMATIONAL.search(prose) and not _has_current_report(prose):
        return 0.35, "advisory_or_question"
    if (_FLOOD_EFFECT.search(prose) and re.search(r"\b(?:triều cường|mưa|ngập|nước dâng)\b", prose)
            and not (_GENERAL.search(prose) or _MODAL.search(prose) or _DRY.search(prose)
                     or _FORECAST.search(prose) or "?" in prose)):
        return 0.80, "observed_disruption"
    if _non_flood_context(prose):
        return 0.25, "non_flood_context"
    # A report of disruption may also discuss prevention. A proposed
    # project alone is insufficient, and a projected impact is not observed.
    present_impact = (
        not _MODAL.search(prose) and not _DRY.search(prose)
        and not _GENERAL.search(prose) and not _FORECAST.search(prose)
        and bool(_IMPACT.search(prose) or re.search(
            r"\b(?:mưa lớn|triều cường)\b.{0,70}\bngập (?:sâu|nặng)\b", prose
        ))
    )
    if _NON_REPORT.search(prose) and not (present_impact or _OBSERVED.search(prose) or _has_current_report(prose)):
        return 0.35, "non_event_or_outlook"
    if (_FORECAST_COMMENT.search(prose) and not _DRY.search(prose)
            and not _FORECAST.search(prose) and not _GENERAL.search(prose)
            and not re.search(r"\b(?:sẽ|nguy cơ|nếu|có thể|chưa|không|dự báo .*ngập)\b", prose)):
        return 0.80, "reported_before_forecast_comment"
    if _GENERAL.search(prose) and not _OBSERVED.search(prose):
        return 0.35, "recurring_or_historical"
    if not re.search(r"\b(?:ngập\w*|lụt|lội|bì bõm|tràn|chết máy|nước dâng|lút|thất thủ|"
                     r"nước lên|thành sông|biển nước|chảy xiết|dắt bộ|tắt máy|hóa sông|hoá sông)\b", prose):
        return 0.25, "no_observation"
    # A separate prevention proposal must not erase a reported impact.
    if (present_impact and _NON_REPORT.search(prose)
            and re.search(r"\b(?:ngập sâu|ngập nặng|lội nước)\b[^.!?]*[.!?]+\s+[^.!?]*\bchống ngập\b", prose)):
        return 0.80, "observed_before_prevention"
    if _NON_EVENT.search(lower) and not _OBSERVED.search(lower):
        return 0.25, "generic_or_figurative"
    # Keep a forecast or a dry area from masking a separate observed event.
    # Mixed-location reports need additional checks before showing a street pin.
    if _has_current_report(prose):
        if not _DRY.search(prose):
            return 0.80, "observed_report"
        if precision == "city" and re.search(
            r"\bnhiều (?:tuyến )?đường\b.{0,45}\bngập\b.{0,60}\bkhu (?:nam|đông|tây|bắc) (?:vẫn )?khô ráo\b", prose
        ):
            return 0.80, "mixed_city_report"
    if _FORECAST.search(lower) and not _OBSERVED.search(lower):
        return 0.35, "forecast"
    if is_policy_or_forecast_non_incident(text):
        return 0.35, "policy_or_forecast"
    severity = analyze_severity_heuristic(text)
    if not severity:
        return 0.25, "no_observation"
    if severity.get("polarity") in ("NEU", "POS"):
        return 0.45, "neutral_or_recovery"
    if (_PRESENT.search(prose) and not _MODAL.search(prose) and not _DRY.search(prose)
            and not re.search(r"\b(?:tránh|chống|giảm|khi|hay|thường|do đâu|vì sao|liệu|từng)\b|\?", prose)):
        return 0.80, "explicit_inundation"
    if (_IMPACT.search(prose) and not _MODAL.search(prose)
            and any(cue in prose for cue in ("ngập", "triều cường", "nước dâng"))):
        return 0.80, "observed_impact"
    if any(cue in lower for cue in _STRONG_CUES):
        return 0.80, "strong_observation"
    return 0.62, "observation"
