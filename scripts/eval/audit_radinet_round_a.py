"""Read-only archive verification and breakdown of the 320 additional posts."""
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "results/v2_experiments"
FINAL = BASE / "a_final_20261228"


def read(path):
    return json.loads(path.read_bytes())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify():
    count = 0
    for name in ("ai_check_20261227", "ai_integrated_20261227", "a1_a2_review_20261227", "a_final_20261228"):
        folder = BASE / name
        manifest = read(folder / "manifest.json")
        for rel, digest in manifest["metrics_sha256"].items():
            require(hashlib.sha256((folder / rel).read_bytes()).hexdigest() == digest, rel)
            count += 1
        # The intermediate document layout was later reformatted. Its old
        # snapshot is not the immutable prefix of the current journal.
        for rel, meta in manifest["documents"].items():
            path = ROOT / rel.replace("\\", "/")
            length = meta.get("prefix_bytes", meta.get("immutable_bytes"))
            digest = meta.get("prefix_sha256", meta.get("immutable_sha256"))
            if name == "a_final_20261228":
                prior = read(BASE / "a1_a2_review_20261227/manifest.json")
                require(digest == prior["documents"][rel]["after"], rel)
            if length and digest and name != "ai_integrated_20261227":
                require(hashlib.sha256(path.read_bytes()[:length]).hexdigest() == digest, rel)
    return count


def breakdown():
    records = {}
    for group, tag in (("draw", "after7"), ("extended", "extended7")):
        data = read(FINAL / (group + ".json"))
        source = data if isinstance(data, list) else data["rows"]
        labels = read(FINAL / (group + "_labels.json"))["rows"]
        gold = {r["id"]: r["label"] for r in labels}
        predictions = read(FINAL / tag / "stream.json")["rows"]
        by_id = {r["id"]: r for r in predictions}
        require(len(source) == len(gold) == len(labels) == len(by_id) == len(predictions), group)
        for item in source:
            key = item["id"]
            r = by_id[key]
            require(key not in records and r["is_real_flood"] == gold[key], key)
            require(r["persisted"] == (r["status"] != "not_served"), key)
            records[key] = dict(r, platform=item["platform"])
    require(len(records) == 320, "sample size")
    result = {}
    for platform in ["all", *sorted({r["platform"] for r in records.values()})]:
        rows = [r for r in records.values() if platform in ("all", r["platform"])]
        counts = Counter()
        for r in rows:
            y = r["is_real_flood"]
            alert = r["status"] == "confirmed"
            if y is None:
                counts["unscored"] += 1
                counts["unscored_alerts"] += int(alert)
                continue
            counts["n"] += 1
            counts[("tp" if alert else "fn") if y else ("fp" if alert else "tn")] += 1
            if y and not alert:
                counts["miss_" + r["status"]] += 1
        den = 2 * counts["tp"] + counts["fp"] + counts["fn"]
        result[platform] = dict(counts, total=len(rows), f1=round(200 * counts["tp"] / den, 2) if den else None)
    locked = read(FINAL / "results.json")["combined"]["after"]
    for k in ("n", "tp", "fp", "tn", "fn", "f1"):
        require(result["all"][k] == locked[k], k)
    for k in ("n", "tp", "fp", "tn", "fn", "total", "unscored", "unscored_alerts"):
        require(result["all"][k] == sum(v.get(k, 0) for g, v in result.items() if g != "all"), k)
    return result


if __name__ == "__main__":
    print(json.dumps({"verified": verify(), "sources": breakdown()}, indent=2))
