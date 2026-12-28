"""Verify paired rows and compute descriptive, ID-paired uncertainty. Run from the project root."""
from sample import *
import sys,math
import numpy as np
sys.path.insert(0,str(here/'v5'))
from replay_ai import summarize
from scripts.evaluate_geolocation import wilson_ci

def paired(rows):
    baseline=rows['v3']
    keys=sorted(baseline)
    rng=np.random.default_rng(20261227)
    ix=rng.integers(len(keys),size=(10000,len(keys)))
    y=np.array([baseline[k]['is_real_flood'] for k in keys],dtype=bool)
    result={}
    for ver,lookup in rows.items():
        assert set(keys)==set(lookup)
        assert all(lookup[k]['is_real_flood']==baseline[k]['is_real_flood'] for k in keys)
        b=np.array([lookup[k]['status']=='confirmed' for k in keys])
        f=200*(y&b)[ix].sum(axis=1)/np.maximum(1,y[ix].sum(axis=1)+b[ix].sum(axis=1))
        if ver=='v3':before=f;initial=b
        ids=lambda m:[k for k,t in zip(keys,m) if t]
        result[ver]=dict(n=len(keys),metrics=summarize(list(lookup.values()))['confirmed'],
            ci95_paired_difference_vs_v3=np.percentile(f-before,[2.5,97.5]).round(2).tolist(),
            ci95_f1=np.percentile(f,[2.5,97.5]).round(2).tolist(),fixed=ids((initial!=y)&(b==y)),
            regressed=ids((initial==y)&(b!=y)),missed=ids(y&~b),false_alarm=ids(~y&b))
    return result

def labeled(rows):
    data={r['id']:r for r in rows if r.get('is_real_flood') is not None}
    assert len(data)==sum(r.get('is_real_flood') is not None for r in rows)
    return data

original=here.parent/'ai_integrated_20261227'
folders=dict(v3=original/'final',v4=here/'v4',v5=here/'v5')
summary={'ci_note':'Paired by article, 10000 resamples, seed 20261227. Does not adjust for repeated events or selection.',
         'temporal_note':'The later set became development data for v5 after the first test. Only the archive reserve remained unseen by v5 design.'}
for name,folder in folders.items():
    assert read(folder/'a1.json')['predictions']==read(original/'final/a1.json')['predictions']
    assert read(folder/'a2.json')['summary']['sources']=={'friend_multimodal_ai':200}
    assert not read(folder/'integrity.json')['checks']['future']
    for record in read(folder/'extra_after.json'):
        assert record['label']==read(here/'review40.json')['rows'][record['id']]['reviewed']
summary['direct']=paired({k:labeled(read(p/'a2.json')['rows']) for k,p in folders.items()})
summary['matched']=paired({k:labeled(read((original/'matched' if k=='v3' else p)/'stream.json')['rows']) for k,p in folders.items()})
summary['extra']=paired({k:labeled([dict(r,is_real_flood=r['label']) for r in read(p/'extra_after.json')]) for k,p in folders.items()})
for k in ('later','independent'):
    summary[k]=paired({tag:labeled(read(here/k/('decision_'+tag+'.json'))['rows']) for tag in folders})
    run=read(here/k/'stream.json')
    assert run['summary']['a2']['all_inputs']['confirmed']==summary[k]['v4' if k=='later' else 'v5']['metrics']
    assert len(run['rows'])==run['summary']['raw_files']
    assert not read(here/k/'consensus.json')['future']
    assert all(not (r['review_root'] and r['on_map']) and
               (not r['in_alert_cluster'] or r['status']=='confirmed') for r in run['rows'])
    summary[k+'_transport']={key:run['summary'][key] for key in ('raw_files','delta_rows','hourly_input','ai','weather','review_count','redis_dashboard_events')}
summary['geolocation']={k:read(p)['metrics'] for k,p in [('original',here/'v5/a1.json'),('random',here/'geo150.json')]}
for k in ('direct','matched','extra','later','independent'):
    for v,s in summary[k].items():
        m=s['metrics']
        print(k,v,[m[x] for x in ['tp','fp','tn','fn','precision_pct','recall_pct','f1_pct']],s['ci95_paired_difference_vs_v3'])
print('archive errors',summary['independent']['v5']['false_alarm'],summary['independent']['v5']['missed'])
write('results.json',summary)
