"""Recompute the evidence without model calls or editing frozen files."""
from pathlib import Path
from collections import Counter
import hashlib,json,sys,subprocess
from scripts.dataset.step24_trace import root,base,priv,sha,read,lines,text
from scripts.dataset.step24_release import canonical,require
from scripts.eval.error_analysis_aste import load_semeval_file,aligned_predictions,compute_sentence_stats,summarize_stats
from scripts.dataset.step24_score import kappa
from AI.adapters.semeval_v2_loader import compute_semeval_v2_metrics
def check():
    if not __debug__:raise RuntimeError('Run without -O')
    a=read(root/'lineage.json')
    ids=read(base/'split_ids.json')['splits']
    labels=read(root/'index_labels.json')
    release=read(root/'manifest.json')
    results=read(root/'scores.json')
    raw=lines(base/'train_triplets.txt')
    assert sha(base/'train_triplets.txt')==release['sets']['H1']['files']['train_triplets.txt']
    assert canonical(root/'lineage.json')==release['lineage_sha256_lf'] and canonical(root/'index_labels.json')==release['labels_sha256_lf']
    assert len(a['train'])==1960 and len(a['rest'])==3544 and len(a['records'])==2500
    assert sorted(a['train']+a['rest'])==list(range(len(raw)))
    assert {r['id'] for r in a['records'] if r['split']=='train'}==set(labels)
    assert all(ids[r['split']][r['index']]==r['id'] for r in a['records'])
    assert len(set(r['id'] for r in a['records']))==2500
    assert all(len({r['source_line'] for r in a['records'] if r['phase']==k})==n for k,n in [(1,500),(2,2000)])
    texts=set(text(raw[i]) for i in a['train'])
    assert len(texts)==a['distinct']==1955
    assert [i for i in a['rest'] if text(raw[i]) in texts]==a['rest_overlap_indices']
    for s in ['dev','test']:assert not texts.intersection(map(text,lines(base/(s+'_triplets.txt'))))
    for name,info in release['sets'].items():
        d=root/'sets'/name
        mappings=read(d/'split_ids.json')['splits']
        prov=list(map(json.loads,lines(d/'provenance_metadata.jsonl')))
        assert len(prov)==info['train']+1376
        for s,idx in mappings.items():
            file=s+'_triplets.txt'
            assert sha(d/file)==info['files'][file]
            assert len(idx)==len(set(idx))==info[s]
            assert all(mappings[q['split']][q['line_idx']]==q['record_id'] for q in prov if q['split']==s)
            if s!='train':assert sha(d/file)==sha(base/file)
    x,g=load_semeval_file(root/'sets/H4/train_triplets.txt')
    for k,field in [('H5','raw'),('H6','verified')]:
        y=aligned_predictions(root/'sets'/k/'train_triplets.txt',x)
        assert all([(list(a),list(o),p) for a,o,p in row]==[tuple(z) for z in labels[ids['train'][i]][field]] for i,row in zip(a['train'],y,strict=True))
        obs=compute_semeval_v2_metrics(g,y)
        saved=results['metrics'][k]
        assert saved['polarity_exact_pair']==kappa(g,y)
        for q,key in [('Triplet_Strict_Match','triplet_strict'),('Triplet_IoU_50','triplet_iou50'),('Aspect_Span','aspect_strict'),('Opinion_Span','opinion_strict')]:
            assert obs[q]['F1']==saved[key]['f1'],(k,key,obs[q],saved[key])
        for p in ['NEG','NEU','POS']:assert saved['per_polarity'][p]['strict']['f1']==obs['Polarity_Per_Class'][p]['F1']
    usage=read(root/'timing.json')
    v=results['usage']
    for k in ['H5','H6','ground']:
        if k not in v:continue
        stage=[r for r in usage if r['stage']==k]
        assert len(set(r['id'] for r in stage))==len(stage)==v[k]['calls']
        for j in ['prompt_tokens','completion_tokens','total_tokens']:
            assert sum(r['usage'][j] for r in stage)==v[k][j]
        assert round(max(r['end'] for r in stage)-min(r['start'] for r in stage),3)==v[k]['elapsed_s']
    if '--private' in sys.argv:
        assert all(sha(Path(k))==digest for k,digest in a['sha256'].items())
        assert all(sha(Path(k))==digest for k,digest in read(root.parent/'SHA256.json').items())
        for k,p in [('H5','raw'),('H6','review'),('ground','ground')]:
            if k in v:
                log=priv/(p+'.jsonl')
                assert sha(log)==v[k]['log_sha256']
                digests={r['id']:hashlib.sha256(r['text'].encode()).hexdigest() for r in map(json.loads,lines(log))}
                assert digests=={r['id']:r['answer_sha256'] for r in usage if r['stage']==k}
    print('Step 2.4 verified: 6 datasets, 2500 origins, 1960 paired labels, independent scoring, token totals.')
if __name__=='__main__':check()
