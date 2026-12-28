"""Evaluate a location index on independent georeferenced flood reports."""

import argparse
import json
import math
import os
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing, nullcontext
from pathlib import Path
from statistics import median

from core.gazetteer import match_all_hotspots
from core.road_geometry import _point_on_road, _road_segments, distance_m, name_key, road_key


Z_95 = 1.959963984540054


def wilson_ci(successes: int, total: int, z: float = Z_95):
    """Exact Wilson score confidence interval (percentages rounded to 2 decimals)."""
    if total <= 0:
        return None
    p = successes / total
    denom = 1.0 + (z * z) / total
    center = (p + (z * z) / (2.0 * total)) / denom
    half = (z / denom) * math.sqrt((p * (1.0 - p)) / total + (z * z) / (4.0 * total * total))
    low = max(0.0, center - half)
    high = min(1.0, center + half)
    return {
        "n": total,
        "correct": successes,
        "accuracy_pct": round(p * 100.0, 2),
        "ci95_low_pct": round(low * 100.0, 2),
        "ci95_high_pct": round(high * 100.0, 2),
    }


def review_rows(rows):
    sources = {}
    for row in rows:
        if "source_file" in row:
            source = row["source_file"]
            if source not in sources:
                sources[source] = json.loads(Path(source).read_text(encoding="utf-8-sig"))
            record = sources[source][row["record_index"]]
            yield {**row, "text": record[row.get("text_field", "text")]}
        else:
            yield row


def _centerline_error(connection, street, point):
    if not connection:
        return None
    key = road_key(street)
    legacy_key = "cach mang thang 8" if key == "cach mang thang tam" else key
    ways = connection.execute("SELECT coordinates FROM named_ways WHERE name IN (?, ?)", (key, legacy_key))
    errors = []
    for (coordinates,) in ways:
        segments = _road_segments({"type": "LineString", "coordinates": json.loads(coordinates)})
        if segments:
            errors.append(distance_m(point, _point_on_road(segments, point)))
    return min(errors, default=None)


def _road_matches(row, pred_street: str) -> bool:
    pred_key = road_key(pred_street)
    if not pred_key:
        return False
    valid = row.get("valid_roads") or ([row["road"]] if row.get("road") else [])
    return any(road_key(r) == pred_key for r in valid if r)


def _summarize_group(bucket_rows):
    lvl_n = sum(1 for x in bucket_rows if x["expected_level"])
    lvl_ok = sum(1 for x in bucket_rows if x["expected_level"] and x["level_correct"])
    road_n = sum(1 for x in bucket_rows if x["has_road_label"])
    road_ok = sum(1 for x in bucket_rows if x["has_road_label"] and x["road_correct"])
    ward_n = sum(1 for x in bucket_rows if x["has_ward_label"])
    ward_ok = sum(1 for x in bucket_rows if x["has_ward_label"] and x["ward_correct"])
    out = {
        "n": len(bucket_rows),
        "level": wilson_ci(lvl_ok, lvl_n) if lvl_n else None,
        "predicted_level_dist": dict(Counter(x["pred_level"] for x in bucket_rows)),
    }
    if road_n:
        out["road"] = wilson_ci(road_ok, road_n)
    if ward_n:
        out["ward"] = wilson_ci(ward_ok, ward_n)
    return out


def evaluate(rows, index):
    os.environ["RADINET_OSM_ROAD_INDEX"] = str(index) if index else ""
    os.environ["RADINET_NOMINATIM_SEARCH_URL"] = ""
    counts = Counter()
    errors, centerline_errors, predictions = [], [], []
    eval_records = []
    error_cases = []
    level_confusion = defaultdict(lambda: Counter())

    opened = closing(sqlite3.connect(index.resolve().as_uri() + "?mode=ro", uri=True)) if index else nullcontext()
    with opened as connection:
        for row in rows:
            counts["reports"] += 1
            matches = match_all_hotspots(row["text"], max_spots=1)
            match = matches[0] if matches else {}
            kind = match.get("coordinate_kind", "unresolved")
            counts[kind] += 1
            level = match.get("precision", "unresolved")
            expected_level = row.get("level")
            level_correct = None
            if expected_level:
                counts["level_labels"] += 1
                level_correct = (expected_level == level)
                counts["correct_level"] += int(level_correct)
                level_confusion[expected_level][level] += 1

            road = row.get("road")
            road_correct = None
            if road or row.get("valid_roads"):
                counts["road_labels"] += 1
                road_correct = _road_matches(row, match.get("street", ""))
                counts["correct_road"] += int(road_correct)
                if not road_correct:
                    counts["wrong_road" if level == "street" else "missed_road"] += 1

            ward_correct = None
            if row.get("ward"):
                counts["ward_labels"] += 1
                ward_correct = (name_key(match.get("ward", "")) == name_key(row["ward"]))
                counts["correct_ward"] += int(ward_correct)

            pin = (match["lat"], match["lon"]) if match else None
            if level == "street":
                centerline = _centerline_error(connection, match.get("street", ""), pin)
                if centerline is not None:
                    centerline_errors.append(centerline)
                    counts["on_centerline"] += int(centerline <= 1)
                if "lat" in row or "lon" in row:
                    point = (float(row["lat"]), float(row["lon"]))
                    if not (-90 <= point[0] <= 90 and -180 <= point[1] <= 180):
                        raise ValueError("Reference point must be a valid latitude and longitude")
                    error = distance_m(point, pin)
                    errors.append(error)
                    counts["within_25m"] += int(error <= 25)
                    counts["within_50m"] += int(error <= 50)

            pred_entry = {
                "id": row.get("id", counts["reports"]),
                "level": level,
                "street": match.get("street", ""),
                "ward": match.get("ward", ""),
                "pin": pin,
                "reason": match.get("resolution_reason"),
            }
            predictions.append(pred_entry)

            cat = row.get("location_category") or expected_level or "unknown"
            src_group = row.get("source_group") or "unknown"
            platform = row.get("platform") or "unknown"
            eval_records.append({
                "id": pred_entry["id"],
                "category": cat,
                "source_group": src_group,
                "platform": platform,
                "expected_level": expected_level,
                "pred_level": level,
                "level_correct": bool(level_correct) if level_correct is not None else False,
                "has_road_label": bool(road or row.get("valid_roads")),
                "road_correct": bool(road_correct) if road_correct is not None else False,
                "has_ward_label": bool(row.get("ward")),
                "ward_correct": bool(ward_correct) if ward_correct is not None else False,
            })

            has_error = (
                (level_correct is False)
                or (road_correct is False)
                or (ward_correct is False)
            )
            if has_error:
                error_cases.append({
                    "id": pred_entry["id"],
                    "location_category": cat,
                    "source_group": src_group,
                    "platform": platform,
                    "expected_level": expected_level,
                    "pred_level": level,
                    "expected_road": row.get("valid_roads") or road,
                    "pred_street": match.get("street", ""),
                    "expected_ward": row.get("ward"),
                    "pred_ward": match.get("ward", ""),
                    "level_correct": level_correct,
                    "road_correct": road_correct,
                    "ward_correct": ward_correct,
                    "reason": match.get("resolution_reason"),
                    "notes": row.get("notes", ""),
                    "text_snippet": " ".join(row["text"].split())[:180],
                })

    errors.sort()
    metrics_ci = {
        "level_accuracy": wilson_ci(counts["correct_level"], counts["level_labels"]),
        "road_accuracy": wilson_ci(counts["correct_road"], counts["road_labels"]),
        "ward_accuracy": wilson_ci(counts["correct_ward"], counts["ward_labels"]),
        "on_centerline_rate": wilson_ci(counts["on_centerline"], len(centerline_errors)),
    }

    by_category = defaultdict(list)
    by_source = defaultdict(list)
    by_platform = defaultdict(list)
    for rec in eval_records:
        by_category[rec["category"]].append(rec)
        by_source[rec["source_group"]].append(rec)
        by_platform[rec["platform"]].append(rec)

    cat_order = ["Street", "Landmark", "Ward", "District", "City", "Outside_Or_NoLoc"]
    ordered_cats = [c for c in cat_order if c in by_category] + [c for c in sorted(by_category) if c not in cat_order]

    return {
        "counts": dict(counts),
        "metrics_95ci": metrics_ci,
        "confusion_matrix_level": {k: dict(v) for k, v in level_confusion.items()},
        "breakdown_by_category": {c: _summarize_group(by_category[c]) for c in ordered_cats},
        "breakdown_by_source_group": {k: _summarize_group(v) for k, v in sorted(by_source.items())},
        "breakdown_by_platform": {k: _summarize_group(v) for k, v in sorted(by_platform.items())},
        "point_predictions": len(errors),
        "median_error_m": round(median(errors), 2) if errors else None,
        "p90_error_m": round(errors[math.ceil(0.9 * len(errors)) - 1], 2) if errors else None,
        "centerline_checks": len(centerline_errors),
        "max_centerline_error_m": round(max(centerline_errors), 3) if centerline_errors else None,
        "error_count": len(error_cases),
        "error_cases": error_cases,
        "predictions": predictions,
    }


def compare(baseline, candidate, threshold):
    levels = {"unresolved": 0, "city": 1, "ward": 2, "street": 3}
    changes = []
    for old, new in zip(baseline["predictions"], candidate["predictions"], strict=True):
        shift = distance_m(old["pin"], new["pin"]) if old["pin"] and new["pin"] else None
        downgraded = levels[new["level"]] < levels[old["level"]]
        changed_road = old["level"] == new["level"] == "street" and road_key(old["street"]) != road_key(new["street"])
        changed_ward = bool(old["ward"] and new["ward"] and name_key(old["ward"]) != name_key(new["ward"]))
        if downgraded or changed_road or changed_ward or (shift is not None and shift > threshold):
            changes.append({"id": new["id"], "shift_m": round(shift, 2) if shift is not None else None,
                            "downgraded": downgraded, "changed_road": changed_road, "changed_ward": changed_ward})
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, help="JSONL with text or a source record, and optional level, road, ward, lat/lon")
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--baseline-index", type=Path)
    parser.add_argument("--baseline-results", type=Path, help="Candidate report saved from an earlier code version")
    parser.add_argument("--review-shift-m", type=float, default=100)
    parser.add_argument("--out", type=Path, help="Optional JSON output file path")
    parser.add_argument("--compact-stdout", action="store_true", help="Print compact summary instead of full per-item predictions")
    args = parser.parse_args()
    with args.reports.open(encoding="utf-8") as stream:
        rows = list(review_rows(json.loads(line) for line in stream if line.strip()))
    if not rows:
        parser.error("At least one independently georeferenced report is required")
    for index in (args.index, args.baseline_index):
        if index is not None and not index.is_file():
            parser.error(f"Index does not exist: {index}")
    baseline = evaluate(rows, args.baseline_index) if not args.baseline_results else json.loads(
        args.baseline_results.read_text(encoding="utf-8-sig")
    )["candidate"]
    candidate = evaluate(rows, args.index)
    if [p["id"] for p in baseline["predictions"]] != [p["id"] for p in candidate["predictions"]]:
        parser.error("Baseline and candidate must use the same sample IDs in the same order")
    result = {
        "eval_file": str(args.reports),
        "n_reports": len(rows),
        "index": str(args.index),
        "baseline": baseline,
        "candidate": candidate,
        "review": compare(baseline, candidate, args.review_shift_m),
    }
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.compact_stdout:
        summary = {
            "eval_file": result["eval_file"],
            "n_reports": result["n_reports"],
            "baseline_95ci": baseline["metrics_95ci"],
            "candidate_95ci": candidate["metrics_95ci"],
            "candidate_by_category": candidate["breakdown_by_category"],
            "candidate_by_source_group": candidate["breakdown_by_source_group"],
            "candidate_error_count": candidate["error_count"],
            "review_changes_count": len(result["review"]),
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
