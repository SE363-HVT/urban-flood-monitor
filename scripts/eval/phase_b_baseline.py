from pathlib import Path
import json, subprocess, sys, hashlib
from scripts.eval.error_analysis_aste import load_semeval_file, aligned_predictions, compute_sentence_stats, summarize_stats
root=Path("results/v2_experiments")
out=root/"phase_b/step21"
out.mkdir(parents=True,exist_ok=True)
gold=Path("data/processed/aste_frozen_v2_real_only/test_triplets.txt")
texts,g=load_semeval_file(gold)
paths=sorted(p for folder in ("main_table","classic_and_ensemble") for p in (root/folder).glob("*_real_only_test_pred.txt"))
assert len(paths)==8
rows=[]
for p in paths:
    name=p.name.split("_real_only")[0]
    target=out/(name+".json")
    subprocess.run([sys.executable,"scripts/eval/error_analysis_aste.py","--pred",str(p),"--out",str(target),"--markdown-out",str(target.with_suffix(".md"))],stdout=subprocess.DEVNULL,check=True)
    r=json.loads(target.read_bytes())
    metrics=json.loads(p.with_name(name+"_real_only_metrics.json").read_bytes())
    o=r["overall"]
    assert o["triplet_strict"]["f1"]==metrics["Triplet_Strict_Match"]["F1"]
    a=compute_sentence_stats(g,aligned_predictions(p,texts))
    import numpy as np
    long=np.array([len(t)>=40 for t in texts])
    slices={k:summarize_stats(a,m) for k,m in [("40+",long),("<40",~long)]}
    tax=r["error_taxonomy_e1_e6"]
    buckets=list(tax["buckets"].values())
    assert sum(b["error_events"] for b in buckets)==tax["total_error_events"]
    for field,side in [("fn_count","gold"),("fp_count","pred")]:
        assert sum(b[field] for b in buckets)==o["triplet_strict"][side]-o["triplet_strict"]["tp"]
    rows.append(dict(model=name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),length=slices))
    print(name,o["triplet_strict"]["f1"],o["per_polarity"]["POS"]["strict"]["f1"],[b["error_events"] for b in buckets], [s["triplet_strict"]["f1"] for s in slices.values()],flush=True)
(out/"length.json").write_text(json.dumps(rows,indent=2),"utf8")
