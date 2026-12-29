"""Compare H5/H6 to H4 only after blind datasets are finalized."""
from scripts.dataset.step24_trace import *
from scripts.eval.error_analysis_aste import load_semeval_file, compute_sentence_stats,summarize_stats,paired_bootstrap_compare
from collections import Counter
import csv
def kappa(gold,pred):
    # Pair only identical location AND opinion indices. No use of polarity to choose a pair.
    cm=Counter()
    for g,z in zip(gold,pred,strict=True):
        d={}
        for a,o,p in g:d.setdefault((a,o),[]).append(p)
        for a,o,p in z:
            if d.get((a,o)):cm[d[a,o].pop(0),p]+=1
    classes=['NEG','NEU','POS']
    n=sum(cm.values());agree=sum(cm[p,p] for p in classes)
    expected=sum(sum(cm[p,q] for q in classes)*sum(cm[q,p] for q in classes) for p in classes)
    return dict(pairs=n,agreements=agree,kappa=round((agree*n-expected)/(n*n-expected),6) if n*n!=expected else None,
                matrix={p:{q:cm[p,q] for q in classes} for p in classes})
def score():
    sets=root/'sets'
    x,g=load_semeval_file(sets/'H4/train_triplets.txt')
    raw=read(priv/'labels.json')
    manifest=read(root/'manifest.json')
    flags=[f for r in raw for f in r['flags']]
    assert [q['id'] for q in raw]==read(sets/'H4/split_ids.json')['splits']['train']
    assert len(set(q['id'] for q in raw))==1960
    assert sha(Path('scripts/dataset/step24_verifier.py'))==read(root/'environment.json')['verifier_sha256']
    changes=Counter(k for r in raw for k in r['events'])
    records={};arrays={}
    duplicate_positions=set(read(root/'lineage.json')['rest_overlap_indices'])
    tr=lines(base/'train_triplets.txt')
    overlap={text(tr[i]) for i in duplicate_positions}
    first=set();unique_clean=[]
    for row in x:
        s=' '.join(row)
        unique_clean.append(s not in overlap and s not in first)
        first.add(s)
    assert sum(unique_clean)==1876
    for key in ('H5','H6'):
        y,z=load_semeval_file(sets/key/'train_triplets.txt')
        assert x==y and len(x)==1960
        arr=arrays[key]=compute_sentence_stats(g,z)
        stats=records[key]=summarize_stats(arr)
        stats['polarity_exact_pair']=kappa(g,z)
        stats['exact_sentences']=sum(set(a)==set(d) for a,d in zip(g,z))
        strict=stats['triplet_strict']
        assert strict['tp']==sum(len(set(a)&set(d)) for a,d in zip(g,z))
        assert strict['f1']==round(200*strict['tp']/(strict['gold']+strict['pred']),2)
        stats['index_errors']=manifest['sets'][key]['index_errors']
        stats['export_nonverbatim']=sum(surface!=y[i][j] for i,tokens in enumerate(x) for j,surface in enumerate(tokens))
        stats['distinct_text_first']=summarize_stats(arr,__import__('numpy').array([i==x.index(s) for i,s in enumerate(x)]))['triplet_strict']
        stats['distinct_no_overlap_first']=summarize_stats(arr,__import__('numpy').array(unique_clean))['triplet_strict']
    pairs=paired_bootstrap_compare(arrays['H6'],arrays['H5'],10000,42)
    usage={}
    wall=list(map(json.loads,lines(priv/'runs.jsonl')))
    stages=[('H5','raw','blind'),('H6','review','retry')]
    if (priv/'ground.jsonl').is_file():stages.append(('ground','ground','ground'))
    receipts=[]
    for key,file,source in stages:
        logs=list(map(json.loads,lines(priv/(file+'.jsonl'))))
        receipts.extend(dict(id=q['id'],stage=key,start=q['start'],end=q['end'],finish=q['finish'],usage=q['usage'],answer_sha256=hashlib.sha256(q['text'].encode()).hexdigest()) for q in logs)
        requests=read(priv/(source+'.json'))
        protocol=read(root/({'raw':'protocol','review':'review_protocol','ground':'ground_protocol'}[file]+'.json'))
        assert protocol['blind_sha256']==sha(priv/(source+'.json'))
        assert {z['id'] for z in logs}=={z['id'] for z in requests}
        assert all(z['end']>=z['start'] and z['usage']['total_tokens']==z['usage']['prompt_tokens']+z['usage']['completion_tokens'] for z in logs)
        assert len(logs)==len(read(priv/(source+'.json')))==len(set(z['id'] for z in logs))
        tokens={k:sum(z['usage'][k] for z in logs) for k in ('prompt_tokens','completion_tokens','total_tokens')}
        assert tokens['total_tokens']==tokens['prompt_tokens']+tokens['completion_tokens']
        usage[key]=dict(**tokens,calls=len(logs),elapsed_s=round(max(z['end'] for z in logs)-min(z['start'] for z in logs),3),
            finish=dict(Counter(z['finish'] for z in logs)),log_sha256=sha(priv/(file+'.jsonl')),api_usd=0)
    usage['total']={k:sum(usage[s][k] for s,f,q in stages) for k in ('prompt_tokens','completion_tokens','total_tokens','calls','api_usd')}
    write(root/'timing.json',receipts)
    usage['verifier_cpu_s']=round(sum(r['end']-r['start'] for r in map(json.loads,lines(priv/'qc_runs.jsonl'))),3)
    usage['sessions']=wall
    usage['total']['model_sessions_s']=round(sum(r['end']-r['start'] for r in wall if not r['pilot']),3)
    stats=dict(outputs=len(flags),**{k:sum(f[k] for f in flags) for k in ['format_error','verbatim_error','unaligned','duplicate']})
    stats['h5_no_exportable']=sum(bool(r['flags']) and not r['raw_labels'] for r in raw)
    stats['h6_no_exportable']=sum('unresolved' in r['events'] for r in raw)
    stats['h5_strict_charging_all_outputs']=round(200*records['H5']['triplet_strict']['tp']/(len(flags)+records['H5']['triplet_strict']['gold']),2)
    stats['sentences_changed']=sum(sorted(z['raw_labels'])!=sorted(z['verified']) for z in raw)
    stats['rejected_first_pass']=sum(v for k,v in changes.items() if k.startswith('reject_'))
    stats['first_pass_events']=dict(changes)
    stats['sentences_any_rejection']=sum(any(k.startswith('reject_') for k in z['events']) for z in raw)
    stats['sentences_any_verbatim_error']=sum(any(f['verbatim_error'] for f in z['flags']) for z in raw)
    stats['fallback_explicit_empty']=sum(r['retry'] and not r['verified'] and 'unresolved' not in r['events'] for r in raw)
    stats['after_rejected_all']=sum(not r['verified'] and bool(r['raw_labels']) for r in raw)
    stats['remaining_reject_rate']=round(stats['h6_no_exportable']*100/len(raw),4)
    stats['raw_id_count']=len(raw)
    stats['h5_nonverbatim_pct']=round(stats['verbatim_error']*100/len(flags),3)
    stats['h5_unaligned_pct']=round(stats['unaligned']*100/len(flags),3)
    stats['first_pass_rejection_pct']=round(stats['rejected_first_pass']*100/len(flags),3)
    stats['qc_passes']={prefix:sum(v for k,v in changes.items() if k.startswith(prefix+'reject_')) for prefix in ('','second_','ground_')}
    write(root/'verifier_actions.json',[dict(id=r['id'],events=r['events'],retry=r['retry'],flags=r['flags']) for r in raw])
    stats['h5_declared_empty']=sum(json.loads(l)['text'].strip()=='[]' for l in lines(priv/'raw.jsonl'))
    assert stats['h5_declared_empty']+stats['h5_no_exportable']==manifest['sets']['H5']['empty']
    stats['technical_empty_ids_h5']=[r['id'] for r in raw if r['flags'] and not r['raw_labels']]
    stats['technical_empty_ids_h6']=[r['id'] for r in raw if 'unresolved' in r['events']]
    stats['format_valid_output_lines']=len(flags)-stats['format_error']
    stats['nonverbatim_pct_valid_format']=round(stats['verbatim_error']*100/stats['format_valid_output_lines'],4)
    stats['alignment_failure_pct_valid_format']=round(stats['unaligned']*100/stats['format_valid_output_lines'],4)
    stats['h5_candidates_kept_after_serialization']=sum(len(r['raw_labels']) for r in raw)
    stats['h6_candidates_kept_after_serialization']=sum(len(r['verified']) for r in raw)
    stats['h6_explicit_empty']=manifest['sets']['H6']['empty']-stats['h6_no_exportable']
    result=dict(metrics=records,paired_h6_minus_h5=pairs,quality=stats,usage=usage)
    write(root/'scores.json',result)
    print({k:v for k,v in stats.items() if not isinstance(v,(list,dict))},usage['total'])
    for k,v in records.items():print(k,v['triplet_strict'],v['triplet_iou50'],v['polarity_exact_pair'])
    print(pairs['metrics']['triplet_strict_f1'])
if __name__=='__main__':score()
