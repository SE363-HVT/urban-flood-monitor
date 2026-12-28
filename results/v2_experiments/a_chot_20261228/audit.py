"""Recompute all report rows from saved per-post decisions. Run with --record once."""
import sys, json, hashlib
from pathlib import Path
from collections import Counter
import numpy as np

here=Path(__file__).resolve().parent
previous=here.parent/'a_final_20261228'
def read(p):return json.loads(p.read_bytes())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def metrics(rows):
    c=Counter()
    for x in rows:
        alert=x['status']=='confirmed'
        y=x['is_real_flood']
        if y is None:
            c['unknown']+=1
            c['uncertain_alert']+=alert
            continue
        c[('tp' if alert else 'fn') if y else ('fp' if alert else 'tn')]+=1
        if y and not alert:c[x['status']]+=1
    tp,tn,fp,fn=[c[k] for k in ('tp','tn','fp','fn')]
    assert tp+tn+fp+fn+c['unknown']==len(rows)
    return dict(total=len(rows),n=tp+tn+fp+fn,unknown=c['unknown'],uncertain_alert=c['uncertain_alert'],
                tp=tp,tn=tn,fp=fp,fn=fn,precision=round(100*tp/max(tp+fp,1),2),
                recall=round(100*tp/max(tp+fn,1),2),f1=round(200*tp/max(2*tp+fp+fn,1),2),
                missed={k:c[k] for k in ('not_served','rejected','suspect','unverified')})
def paired(before,after):
    def data(rows):return {x['id']:(x['is_real_flood'],x['status']=='confirmed') for x in rows if x['is_real_flood'] is not None}
    a,b=data(before),data(after)
    assert a.keys()==b.keys() and all(a[k][0]==b[k][0] for k in a)
    keys=sorted(b)
    y=np.array([a[k][0] for k in keys],bool)
    ix=np.random.default_rng(28122026).integers(len(keys),size=(10000,len(keys)))
    def f(d):
        p=np.array([d[k][1] for k in keys])
        return 200*(p&y)[ix].sum(1)/np.maximum(1,y[ix].sum(1)+p[ix].sum(1))
    return np.percentile(f(b)-f(a),[2.5,97.5]).round(2).tolist()
def audit():
    if not __debug__:raise RuntimeError('Use python without -O')
    for p,h in read(here/'freeze.json').items():assert digest(here/p)==h
    for p,h in read(here/'code_lock.json').items():assert digest(Path(p))==h,p
    out={'traffic':{},'sources':{}}
    groups={}
    for tag,n,src in [('core400',400,None),('after7',240,'draw'),('extended7',80,'extended'),('fresh',84,'fresh'),('archive7',100,'reserve'),('later7',83,'sample')]:
        p=here/('repeat83' if tag=='later7' else tag)
        run=read(p/'stream.json')
        s,r=run['summary'],run['rows']
        assert len({x['id'] for x in r})==len(r)==n==s['raw_files']==sum(k['input'] for k in s['progress'])
        valid=sum(x['persisted'] for x in r)
        assert valid==s['normalized_files']==s['hourly_input']==s['delta_rows']
        assert s['ai']=={'friend_multimodal_ai':valid} and s['fallback']=={'None':valid},(tag,s['ai'])
        assert s['dashboard_file_redis_ids_equal'] and s['dashboard_from']=='redis'
        assert not read(p/'consensus.json')['future']
        proof=read(p/'integrity.json')
        assert proof['delta']==valid and proof['redis']==s['redis_dashboard_events']+s['review_count']
        out['traffic'][tag]=[n,n-valid,valid,s['hourly_input'],s['redis_dashboard_events'],s['review_count']]
        if src:
            labels={x['id']:x['label'] for x in read(here/(src+'_labels.json'))['rows']}
            raw=read(here/(src+'.json'))
            platforms={x['id']:x['platform'] for x in (raw if isinstance(raw,list) else raw['rows'])}
            assert labels=={x['id']:x['is_real_flood'] for x in r}
            for x in r:x['platform']=platforms[x['id']]
        else:
            out['gis']=s['a1']
            r=[x for x in r if 'is_real_flood' in x]
            assert len(r)==200
        groups[tag]=r
        out[tag]=metrics(r)
        assert out[tag]['f1']==s['a2']['all_inputs']['confirmed']['f1_pct']
    allrows=groups['after7']+groups['extended7']
    assert len({x['id'] for x in allrows+groups['fresh']})==404
    out['all']=metrics(allrows)
    for source in sorted({x['platform'] for x in allrows}):
        out['sources'][source]=metrics([x for x in allrows if x['platform']==source])
    for k in ('total','n','unknown','tp','tn','fp','fn'):
        assert sum(x[k] for x in out['sources'].values())==out['all'][k]
    for tag in ('before','after7'):
        old=read(previous/tag/'stream.json')['rows']
        out['old_'+tag]=metrics(old)
        out['delta_'+tag]=paired(old,groups['after7'])
    for k in ('manual','logistic'):
        m=read(here/'cv.json')[k]
        assert sum(m['confusion_matrix'].values())==200
        out[k]=dict(**m['confusion_matrix'],n=200,f1=m['f1_pct'])
    for tag in ['geo_labels','places150']:
        out[tag]=read(here/(tag+'.json'))['metrics']
    return out
if __name__=='__main__':
    result=audit()
    path=here/'verified.json'
    if '--record' in sys.argv:
        with path.open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
    else:assert result==read(path)
    print('PASS',result['traffic'],result['all'],result['fresh'])
