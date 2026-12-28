"""Release only reviewed candidates. M6 ranking uses aligned development predictions exclusively."""
from scripts.dataset.phase_b_review import score
from scripts.dataset.phase_b_pack import package, names, work, m0, dump, load, ks, norm, digest
from scripts.eval.error_analysis_aste import load_semeval_file, aligned_predictions, compute_sentence_stats, summarize_stats
import argparse, json, random, shutil, tempfile
from pathlib import Path


def approved(answer):
    result=score(answer)
    if load(answer).get('protocolApproved') is not True:
        raise ValueError('Cần Thuận xác nhận phương án M1 lọc, M2 ngắn và M5 quy tắc.')
    pools={}
    for name in names:
        removed=set(result[name]['remove'])
        rows=[r for i,r in enumerate(load(work/(name+'.json')),1) if f'{name}-{i}' not in removed]
        if not rows or not any(r['labels'] for r in rows) or ks(rows)>=.25:
            raise ValueError(f'{name}: KS sau duyệt không đạt hoặc thiếu dữ liệu')
        pools[name]=rows
    return pools,result


def rank(pools, dev_dir, models):
    texts,gold=load_semeval_file(m0/'dev_triplets.txt')
    if len(gold)!=688:raise ValueError('Unexpected dev size')
    scores={}
    for name in pools:
        by_model={}
        for model in models:
            p=dev_dir/f'{model}_{name}_dev_pred.txt'
            preds=aligned_predictions(p,texts)
            summary=summarize_stats(compute_sentence_stats(gold,preds))
            by_model[model]=dict(strict=summary['triplet_strict']['f1'],pos=summary['per_polarity']['POS']['strict']['f1'],sha256=digest(p))
        scores[name]=by_model
    ordered=sorted(scores,key=lambda k:(-sum(s['strict'] for s in scores[k].values()),-sum(s['pos'] for s in scores[k].values()),k))
    return ordered,scores


def mixes(pools,order):
    for count in (2,3):
        keys=order[:count]
        groups={n:list(pools[n]) for n in keys}
        rng=random.Random(42)
        for rows in groups.values():rng.shuffle(rows)
        seen=set();pool=[]
        # Round robin until a pool is exhausted, never duplicate or sample with replacement.
        while any(groups.values()):
            for n,rows in groups.items():
                if rows:
                    row=rows.pop()
                    key=norm(row['text'])
                    if key in seen:continue
                    pool.append(dict(row,method=n));seen.add(key)
        for ratio in (.3,.5,1.):
            target=round(5504*ratio)
            status=dict(methods=keys,available=len(pool),target=target,ratio=ratio)
            sample=pool[:target]
            if len(sample)<target:status['blocked']='insufficient_unique_rows'
            else:
                status['ks']=ks(sample)
                if status['ks']>=.25:status['blocked']='KS'
            yield f'm6_top{count}_{int(ratio*100)}',status,sample


def export(answer,out,dev_dir=None,models=('phobert_base_v2','bartpho_syllable')):
    if out.exists():raise FileExistsError(out)
    pools,report=approved(answer)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root=Path(tmp)/'delivery'
        root.mkdir()
        dump(root/'review_summary.json',report)
        if dev_dir:
            order,scores=rank(pools,dev_dir,models)
            trials={}
            for name,status,sample in mixes(pools,order):
                trials[name]=status
                if 'blocked' not in status:
                    package(name,sample,root)
                    dump(root/(name+'.json'),sample)
            dump(root/'dev_selection.json',dict(order=order,scores=scores,trials=trials))
        else:
            for name,rows in pools.items():
                meta=package(name,rows,root)
                meta['status']='REVIEWED_SAMPLE'
                dump(root/('aste_v2_aug_'+name)/'split_metadata.json',meta)
                dump(root/(name+'.json'),rows)
        root.rename(out)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('answer',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--dev-dir',type=Path)
    parser.add_argument('--models',nargs='+',default=['phobert_base_v2','bartpho_syllable'],choices=['phobert_base_v2','bartpho_syllable'])
    args=parser.parse_args()
    export(args.answer,args.out,args.dev_dir,tuple(dict.fromkeys(args.models)))
