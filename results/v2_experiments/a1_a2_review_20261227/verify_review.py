"""Read-only integrity and independent recomputation. Run from the project root without -O."""
from pathlib import Path
from collections import Counter
import json
import hashlib
import random
import re
import sys

here = Path(__file__).resolve().parent
old = here.parent / "ai_integrated_20261227"
first = here.parent / "ai_check_20261227"

def read(p):
    return json.loads(p.read_bytes())

def get(p):
    return read(here / (p + ".json"))

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def verify(root, hashes):
    for k, expected in hashes.items():
        p = root / k
        assert digest(p) == expected, p

def score(rows, label="is_real_flood"):
    truth = {x["id"]: x[label] for x in rows if x.get(label) is not None}
    assert len(truth) == sum(x.get(label) is not None for x in rows)
    predicted = {x["id"] for x in rows if x["status"] == "confirmed"} & truth.keys()
    pos = {k for k, value in truth.items() if value == 1}
    tp = len(pos & predicted)
    return truth, dict(tp=tp, fp=len(predicted-pos), tn=len(truth)-len(pos|predicted), fn=len(pos-predicted),
                       precision_pct=round(100*tp/len(predicted), 2), recall_pct=round(100*tp/len(pos), 2),
                       f1_pct=round(200*tp/(len(pos)+len(predicted)), 2))

def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    total = 0
    for root in [first, old]:
        hashes = read(root / "manifest.json")["metrics_sha256"]
        verify(root, hashes)
        total += len(hashes)
    assert total == 74
    verify(Path.cwd(), get("lock")["files"])
    lock = get("v5_lock")
    verify(Path.cwd(), lock["code"])
    assert digest(here/"reserve.json") == lock["reserve"]
    assert digest(here/"reserve_labels.json") == get("reserve_lock")["sha256"]
    assert digest(here/"geo_labels.json") == lock["geo"]
    results = get("results")
    labels = {}
    for tag, base in (("v3",old/"final"),("v4",here/"v4"),("v5",here/"v5")):
        match = old / "matched" if tag=="v3" else base
        tests = {"direct":read(base/"a2.json")["rows"], "matched":read(match/"stream.json")["rows"],
                 "extra":read(base/"extra_after.json")}
        for key in ["later","independent"]:
            tests[key] = get(key+"/decision_"+tag)["rows"]
        for key, rows in tests.items():
            gold, metrics = score(rows,"label" if key == "extra" else "is_real_flood")
            assert labels.setdefault(key, gold) == gold
            item = results[key][tag]
            assert len(gold) == item["n"] and metrics.items() <= item["metrics"].items(), (key,tag,metrics)
            print(key, tag, len(gold), metrics["f1_pct"])
    assert labels["matched"] == labels["direct"]
    assert {r["id"] for r in get("review11")} == set(results["matched"]["v3"]["missed"]+results["matched"]["v3"]["false_alarm"])
    assert {x["id"]: x["reviewed"] for x in get("review40")["rows"] if x["reviewed"] is not None} == labels["extra"]
    for cohort, n, count, gold, tag in [("v4",400,354,None,None), ("v5",400,354,None,None),
                                        ("later",83,75,"labels","v4"), ("independent",100,82,"reserve_labels","v5")]:
        run=get(cohort+"/stream")
        s,rows=run["summary"],run["rows"]
        assert len({r["id"] for r in rows}) == len(rows) == n == s["raw_files"] == sum(x["input"] for x in s["progress"])
        assert s["delta_rows"] == s["hourly_input"] == count == sum(bool(r["persisted"]) for r in rows)
        assert s["ai"] == {"friend_multimodal_ai":count} and s["fallback"] == {"None":count}
        assert s["dashboard_file_redis_ids_equal"] and not get(cohort+"/consensus")["future"]
        if gold:
            assert labels[cohort] == {r["id"]:r["label"] for r in get(gold)["rows"] if r["label"] is not None}
            original = {r["id"]:r for r in rows}
            for d in get(cohort+"/decision_"+tag)["rows"]:
                r = original[d["id"]]
                assert d["is_real_flood"] == r["is_real_flood"]
                if r["persisted"]:
                    assert d["status"] == r["status"] and d["components"] == r["scores"]
                else:
                    assert d["status"] == "not_served"
    assert Counter(r["is_real_flood"] for r in get("independent/stream")["rows"] if r["on_map"]) == {0:16, 1:20, None:7}
    err = results["independent"]["v5"]
    assert sorted(err["false_alarm"] + err["missed"]) == sorted(x["id"] for x in get("error_review")["archive"])
    rows = get("geo_labels")["rows"]
    pred = get("geo150")["predictions"]
    assert len(rows) == len(pred) == 150 and all(x["id"] == y["id"] for x,y in zip(rows,pred))
    assert sum(x["level"] == y["level"] for x,y in zip(rows,pred)) == 133
    places = get("places150")
    assert digest(places["source"]) == places["sha256"]
    chosen = random.Random(places["seed"]).sample(read(Path(places["source"])),150)
    assert [r["name"] for r in chosen] == [r["ward"] for r in places["rows"]]
    assert all(r["correct"] for r in places["rows"])
    assert get("regression")["passed"] == 98
    for k,info in read(first/"manifest.json")["documents"].items():
        raw = Path(k).read_bytes()
        assert hashlib.sha256(raw[:info["prefix_bytes"]]).hexdigest() == info["prefix_sha256"]
        tail = raw[info["prefix_bytes"]:].decode("utf8")
        assert all(word not in tail for word in ["Làm ngay khi chờ","Việc tiếp theo của Thuận","Tin âm","tin âm","dương giả"])
        for dest in re.findall(r"\]\(([^)]+)\)",tail):
            if "a1_a2_review_20261227" in dest:
                assert (Path(k).parent / dest.split("#")[0]).is_file(), dest
    if (here/"manifest.json").exists():
        verify(here,get("manifest")["metrics_sha256"])
    print("PASS: 74 earlier files, locked inputs, reports, per-article scores and stream checks")

if __name__ == "__main__":
    main()
