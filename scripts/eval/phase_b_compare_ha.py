"""Score archived predictions on identical splits. Compare on dev, report test separately."""
from pathlib import Path
import json
import hashlib
from scripts.eval.error_analysis_aste import load_semeval_file, aligned_predictions, compute_sentence_stats, summarize_stats

base = Path("results/v2_experiments")
work = base / "phase_b"
gold = Path("data/processed/aste_frozen_v2_real_only")


def compute():
    rows = []
    inventory = json.loads((work / "ha_inventory.json").read_bytes())
    for item in inventory["weights"]:
        path = item["path"]
        name = dict(phobert="phobert_base_v2", bartpho="bartpho_syllable", bilstm_crf="bilstm_crf",
                    xlm_roberta="xlmr_base", vit5="vit5_base")[path.split("/")[1]]
        group, variant = path.split("checkpoints_v2_")[1].split("/")[0].split("_", 1)
        folder = {"ha1": "main_table", "ha2": "classic_and_ensemble", "ha3": "ablation_6dirs"}[group]
        row = dict(group=group, model=name, variant=variant, deployed=item["used_in_service"])
        for split, expected, triples in [("dev", 688, 954), ("test", 688, 959)]:
            texts, labels = load_semeval_file(gold / f"{split}_triplets.txt")
            if len(texts) != expected or sum(map(len,labels)) != triples:
                raise ValueError(split)
            p = base / folder / f"{name}_{variant}_{split}_pred.txt"
            pred = aligned_predictions(p, texts)
            stats = summarize_stats(compute_sentence_stats(labels, pred))
            row[split] = dict(file=p.as_posix(), sha256_lf=hashlib.sha256(p.read_text("utf8").encode()).hexdigest(),
                              strict=stats["triplet_strict"], pos=stats["per_polarity"]["POS"]["strict"])
        rows.append(row)
    if len({(r["model"], r["variant"]) for r in rows}) != 18:
        raise ValueError("Incomplete inventory")
    return sorted(rows, key=lambda r:-r["dev"]["strict"]["f1"])


def paired(rows):
    from scripts.eval.error_analysis_aste import paired_bootstrap_compare
    results = []
    for model, alternative in [("phobert_base_v2", "ablation_expert"), ("bartpho_syllable", "ablation_phase4")]:
        variants = {r["variant"]: r for r in rows if r["model"] == model}
        for split, new, old in [("test", "allsyn", "real_only"), ("dev", alternative, "allsyn")]:
            texts, labels = load_semeval_file(gold / f"{split}_triplets.txt")
            stats = [compute_sentence_stats(labels, aligned_predictions(Path(variants[v][split]["file"]), texts))
                     for v in (new, old)]
            results.append(dict(model=model, split=split, a=new, b=old,
                                **paired_bootstrap_compare(*stats, n_resamples=10000, seed=42)))
    return results


if __name__ == "__main__":
    rows = compute()
    print(json.dumps(dict(scores=rows, paired=paired(rows)), indent=2))
