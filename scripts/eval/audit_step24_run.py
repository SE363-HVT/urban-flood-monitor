"""Replay the frozen inference logs on the originating machine without new generation."""
from datetime import datetime, timedelta, timezone
import json

from scripts.dataset.step24_trace import base, root, priv, lines, text, read, write, sha, trace
from scripts.dataset.step24_verifier import process, run


def audit():
    if not __debug__:
        raise RuntimeError("Use python without -O")
    trace()
    old = base.parent / "aste_frozen_real_only"
    ids = read(base / "split_ids.json")["splits"]
    assert ids == read(old / "split_ids.json")["splits"]
    counts = {}
    for split, keys in ids.items():
        file = split + "_triplets.txt"
        assert list(map(text, lines(old / file))) == list(map(text, lines(base / file)))
        assert len(keys) == len(set(keys))
        counts[split] = [len(set(keys) & {f"master_{j:05d}" for j in group})
                         for group in (range(500), range(500, 2500))]
    assert counts == {"train": [388, 1572], "dev": [55, 210], "test": [57, 218]}
    expected = {f"master_{i:05d}" for i in range(2500)} & set(ids["train"])
    ref = dict(zip(ids["train"], map(text, lines(base / "train_triplets.txt")), strict=True))
    labels = read(root / "index_labels.json")
    assert set(labels) == expected
    stages = {}
    limits = []
    sessions = [r for r in map(json.loads, lines(priv / "runs.jsonl")) if not r["pilot"]]
    assert len(sessions) == 3
    for j, (stage, name, source, prefix, size) in enumerate([
        ("H5", "raw", "blind", "", 1960),
        ("review", "review", "retry", "review_", 496),
        ("ground", "ground", "ground", "ground_", 61),
    ]):
        protocol = read(root / (prefix + "protocol.json"))
        path = priv / (source + ".json")
        assert sha(path) == protocol["blind_sha256"]
        requests = read(path)
        batch = {r["id"] for r in requests}
        assert len(requests) == len(batch) == size
        assert batch == expected if j == 0 else batch < expected
        expected = batch
        assert all(r == {"id": r["id"], "sentence": ref[r["id"]]} for r in requests)
        logs = list(map(json.loads, lines(priv / (name + ".jsonl"))))
        assert len(logs) == size and {r["id"] for r in logs} == batch
        for r in logs:
            assert sessions[j]["start"] <= r["start"] <= r["end"] <= sessions[j]["end"]
            assert r["text"].strip()
            if r["finish"] == "stop":
                continue
            assert stage == "ground" and r["finish"] == "length"
            assert r["usage"]["completion_tokens"] == protocol["max_tokens"]
            key = r["id"]
            parts = r["text"].strip().splitlines()
            assert any(line.startswith(parts[-1]) for line in parts[:-1])
            trimmed = "\n".join(dict.fromkeys(parts[:-1]))
            kept = process(ref[key], trimmed)[1]
            assert json.loads(json.dumps(kept)) == labels[key]["verified"]
            limits.append(dict(id=key, repeated_line=parts[-1] in parts[:-1],
                               retained=len(kept), unchanged=True))
        ends = sorted(r["end"] for r in logs)
        stages[stage] = dict(unique=size, missing=0, extra=0, duplicate=0,
                             milestones_vn={str(k): datetime.fromtimestamp(
                                 ends[k-1], timezone(timedelta(hours=7))).isoformat(timespec="milliseconds")
                                 for k in ([1700, 1960] if not j else [size])})
    assert len(limits) == 3 and sum(x["retained"] for x in limits) == 4
    replay = run({r["id"]: r for r in map(json.loads, lines(priv / "review.jsonl"))},
               {r["id"]: r for r in logs})
    assert json.loads(json.dumps(replay)) == read(priv / "labels.json")
    write(root / "audit_run.json", dict(phase1_phase2=counts, same_ids_and_text_both_versions=True,
          stages=stages, length_limits=limits, replayed=1960, old_split_sha256=sha(old / "split_ids.json")))
    print("Source, requests, sessions, lengths and H5/H6 replay verified")


if __name__ == "__main__":
    audit()
