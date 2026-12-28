"""Read-only audit of each replay. Use --record once to save a new summary."""
import json
from pathlib import Path
import hashlib
import numpy as np
import sys
from collections import Counter

here = Path(__file__).resolve().parent
prior = here.parent / 'a1_a2_review_20261227'
def read(p):
    return json.loads(p.read_bytes())

def check(root, files):
    for f, sig in files.items():
        assert hashlib.sha256((root/f).read_bytes()).hexdigest()==sig, f

def by_id(rows):
    return {r['id']:(int(r['is_real_flood']),int(r['status']=='confirmed')) for r in rows if r.get('is_real_flood') is not None}

def pair(a,b):
    old,new=by_id(a),by_id(b)
    keys=sorted(old)
    assert keys==sorted(new) and all(old[k][0]==new[k][0] for k in keys)
    y=np.array([old[k][0] for k in keys],bool)
    idx=np.random.default_rng(28122026).integers(len(keys),size=(10000,len(keys)))
    def calc(data):
        pred=np.array([data[k][1] for k in keys],bool)
        f1=200*(y&pred)[idx].sum(1)/np.maximum(1,y[idx].sum(1)+pred[idx].sum(1))
        tp=int((pred&y).sum())
        fp=int((pred&~y).sum())
        fn=int((~pred&y).sum())
        return pred,f1,dict(n=len(y),tp=tp,fp=fp,tn=len(y)-tp-fp-fn,fn=fn,
            precision=round(100*tp/max(1,tp+fp),2),recall=round(100*tp/max(1,tp+fn),2),
            f1=round(200*tp/max(1,2*tp+fp+fn),2))
    p,f,prev=calc(old)
    q,g,latest=calc(new)
    ids=lambda z:[k for k,v in zip(keys,z) if v]
    return dict(before=prev,after=latest,delta95=np.percentile(g-f,[2.5,97.5]).round(2).tolist(),
                f1_interval=np.percentile(g,[2.5,97.5]).round(2).tolist(),corrected=ids((p!=y)&(q==y)),
                regressed=ids((p==y)&(q!=y)),false_alarms=ids(q&~y),misses=ids(y&~q))

def main():
    if not __debug__:raise RuntimeError("Run without -O")
    for d in (prior,here.parent/'ai_integrated_20261227',here.parent/'ai_check_20261227'):
        check(d,read(d/'manifest.json')['metrics_sha256'])
    check(here,read(here/'lock.json'))
    check(here,read(here/'lock2.json'))
    check(Path.cwd(),read(here/'final_lock.json'))
    assert all(not x['changed'] for x in read(here/'prevention_check.json').values())
    assert sum(x['n'] for x in read(here/'prevention_check.json').values())==943
    assert sum(x['correct'] for x in read(here/'review21.json'))==21
    runs={}
    traffic={}
    for tag,n in [('before',240),('after',240),('archive',100),('later',83),('extended',80),('core400',400)]:
        folder=here/({'after':'after7','later':'later7','archive':'archive7','extended':'extended7'}.get(tag,tag))
        data=read(folder/'stream.json')
        s,r=data['summary'],data['rows']
        assert len({x['id'] for x in r})==len(r)==s['raw_files']==sum(b['input'] for b in s['progress'])==n
        assert s['hourly_input']==s['delta_rows']==s['normalized_files']==sum(x['persisted'] for x in r)
        assert s['ai']=={'friend_multimodal_ai':s['delta_rows']} and s['fallback']=={'None':s['delta_rows']},tag
        assert s['dashboard_file_redis_ids_equal'] and s['dashboard_from']=='redis'
        assert not read(folder/'consensus.json')['future']
        assert all(not(x['on_map'] and x['review_root']) for x in r)
        traffic[tag]={k:s.get(k) for k in ['kafka_input','raw_files','delta_rows','hourly_input','ai','fallback','redis_dashboard_events','review_count','weather','weather_reused','matched_weather']}
        evidence=read(folder/'integrity.json')
        assert evidence['raw']==n and not evidence['future'] and evidence['delta']==s['delta_rows']
        runs[tag]=r
    def extra(folder):
        return [dict(x,is_real_flood=x['label']) for x in read(folder/'extra_after.json')]
    result={'traffic':traffic}
    result['draw_frozen']=pair(runs['before'],read(here/'after/stream.json')['rows'])
    changes=read(here/'rule_changes.json')
    assert not changes['extended']['changed'] and not changes['archive']['changed']
    assert read(here/'direct7/media.json')['async_stream']['primary_unchanged']
    assert read(here/'regression.json')['passed']==102
    for tag, name in [('after','draw'), ('extended','extended'), ('later','sample'), ('archive','reserve')]:
        lab={x['id']:x['label'] for x in read(here/(name+'_labels.json'))['rows']}
        assert lab=={x['id']:x['is_real_flood'] for x in runs[tag]}
    for group,rows in [('extended',runs['extended']),('combined',runs['after']+runs['extended'])]:
        x=pair(rows,rows)
        result[group]={k:x[k] for k in ['after','f1_interval','false_alarms','misses']}
        print(group,x['after'],x['f1_interval'])
    assert result['combined']['after']['n']==251
    for name,a,b,n in [
        ('draw',runs['before'],runs['after'],189),
        ('archive',read(prior/'independent/stream.json')['rows'],runs['archive'],88),
        ('later',read(prior/'later/decision_v5.json')['rows'],runs['later'],75),
        ('core',read(prior/'v5/stream.json')['rows'],runs['core400'],200),
        ('direct',read(prior/'v5/a2.json')['rows'],read(here/'direct7/a2.json')['rows'],200),
        ('extra',extra(prior/'v5'),extra(here/'direct7'),34)]:
        x=pair(a,b)
        assert x['after']['n']==n
        result[name]=x
        print(name,x['before']['f1'],x['after'],x['delta95'],x['regressed'])
    assert read(here/'direct7/a2.json')['summary']['sources']=={'friend_multimodal_ai':200}
    result['gis']={f:read(here/(f+'.json'))['metrics'] for f in ['direct7/a1','geo150','places150']}
    if '--record' in sys.argv:
        with (here/'results.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
    else:
        assert result==read(here/'results.json')
    if (here/'manifest.json').exists():
        manifest=read(here/'manifest.json')
        check(here,manifest['metrics_sha256'])
        for file,info in manifest['documents'].items():
            assert hashlib.sha256(Path(file).read_bytes()[:info['prefix_bytes']]).hexdigest()==info['prefix_sha256']

if __name__=='__main__':main()
