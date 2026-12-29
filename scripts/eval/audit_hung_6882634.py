"""Audit the 6882634 handoff from the repository root. No training or release changes."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import subprocess
import tempfile

from AI.adapters.semeval_v2_loader import compute_semeval_v2_metrics
from scripts.dataset.phase_b_human import materialize, names, work, load
from scripts.dataset.phase_b_release import rank, mixes
from scripts.eval.error_analysis_aste import load_semeval_file, aligned_predictions

DATA = "9e049502c36fc2b39deae7ba9f62ea05571fa162"
HANDOFF = "68826341ac95f81b35efebe77c974020fe2ab2d0"
MODELS = {"phobert_base_v2": "vinai/phobert-base-v2", "bartpho_syllable": "vinai/bartpho-syllable-base"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_text(encoding="utf8").encode()).hexdigest()


def audit():
    release = work / "release_v1"
    dev, bench = work / "dev_from_hung", work / "benchmark_m1_m5"
    manifest = load(release/"manifest.json")
    check(manifest["review_version"] == "cdf75a6de13a7f86", "Wrong release")
    results = {}
    files = set()
    hashes = {}
    with tempfile.TemporaryDirectory() as td:
        restored = Path(td)/"data"
        materialize(release, restored)
        for method in names:
            folder = restored / ("aste_v2_aug_" + method)
            splits = {k: folder / (k + "_triplets.txt") for k in ("train","dev","test")}
            check(len(load_semeval_file(splits["train"])[0]) == 5504 + manifest["methods"][method]["retained"], method)
            for name, model in MODELS.items():
                tag = name + "_" + method
                metrics = bench / (tag + "_metrics.json")
                files.add(metrics)
                m = load(metrics)
                check(m["data_commit"] == DATA and m["release_id"] == manifest["review_version"], tag+" release")
                check(m["method"] == method and m["model_name"] == model and m["format"] == "semeval_v2",tag)
                check(m["seed"] == m["random_seed"] == 42 and m["selection_criterion"] == "dev_triplet_strict_f1",tag+" config")
                check((m["num_beams"],m["surface_delimiter"],m["target_mode"]) == (4,"|","surface")
                      if name.startswith("bart") else m["max_len"] == 256,tag+" decoding")
                for split,path in splits.items():
                    check(digest(path)==m[split+"_sha256"], tag+" "+split)
                row = dict(train_sha256=m["train_sha256"], seed=m["seed"], train_seconds=m["train_time_sec"])
                for split,location,total in [("dev",dev,954),("test",bench,959)]:
                    path = location / (tag+"_"+split+"_pred.txt")
                    files.add(path)
                    check(Path(m["dev_predictions_file" if split=="dev" else "semeval_predictions_file"]).name == path.name,tag+" path")
                    texts, gold = load_semeval_file(splits[split])
                    check(len(texts)==688 and sum(map(len,gold))==total,tag+" size")
                    pred = aligned_predictions(path,texts)
                    h = digest(path)
                    check(h not in hashes and h!=digest(splits[split]),tag+" duplicate predictions")
                    hashes[h] = path.name
                    scores = compute_semeval_v2_metrics(gold,pred)
                    if split=="test":
                        mismatch = [k for k,v in scores.items() if m.get(k)!=v]
                        check(not mismatch,tag+str(mismatch))
                    strict = scores["Triplet_Strict_Match"]
                    correct = sum(len(set(g)&set(p)) for g,p in zip(gold,pred,strict=True))
                    check(strict["Correct"] == correct and strict["F1"] == round(200*correct/(total+sum(map(len,pred))),2),tag+" independent F1")
                    row[split] = dict(strict=strict, polarities=scores["Polarity_Per_Class"],iou50=scores["Triplet_IoU_50"]["F1"])
                row["missing"] = [k for k in ("best_epoch","learning_rate","batch_size") if k not in m and "ckpt_"+k not in m]
                results[tag]=row
    check(len(files)==30,"incomplete handoff")
    for path in files:
        src=subprocess.check_output(["git","show",HANDOFF+":"+path.as_posix()])
        check(src.decode().replace("\r\n","\n")==path.read_text("utf8"),path)
    pools={n:load(release/(n+".json")) for n in names}
    order, scores=rank(pools,dev,list(MODELS))
    for method in order:
        for model in MODELS:
            check(scores[method][model]["strict"]==results[model+"_"+method]["dev"]["strict"]["F1"],method)
    return dict(commit=HANDOFF,data_commit=DATA,files=len(files),runs=results,rank_dev_only=order,
                m6_capacity={key:status for key,status,_ in mixes(pools,order)})


if __name__ == "__main__":
    result=audit()
    print(result["rank_dev_only"],result["m6_capacity"])
    with (work/"audit_hung_6882634.json").open("x",encoding="utf8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
