"""Paired diagnostics using only frozen rows. Confidence intervals condition on this labeled set."""
from replay_ai import out, save, read, summarize
from collections import Counter
from pathlib import Path
import numpy as np
import hashlib

base=out.parents[1]/"ai_check_20261227"
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def paired(before,after):
    old={x['id']:x for x in before}
    new={x['id']:x for x in after}
    assert set(old)==set(new) and len(old)==len(after)==len(before)
    ids=sorted(old)
    y=np.array([old[i]['is_real_flood'] for i in ids],dtype=bool)
    assert all(old[i]['is_real_flood']==new[i]['is_real_flood'] for i in ids)
    def decisions(d):return np.array([d[i]['status']=='confirmed' for i in ids])
    a,b=decisions(old),decisions(new)
    rng=np.random.default_rng(20261227)
    ix=rng.integers(0,len(y),size=(10000,len(y)))
    def f1(p):
        den=(p[ix].sum(axis=1)+y[ix].sum(axis=1))
        return np.divide(200*(p&y)[ix].sum(axis=1),den,where=den!=0,out=np.full(len(ix),np.nan))
    def pct(z):return np.nanpercentile(z,[2.5,97.5]).round(2).tolist()
    fa,fb=f1(a),f1(b)
    def pick(mask):return [i for i,yes in zip(ids,mask) if yes]
    return dict(n=len(ids),before=summarize(before),after=summarize(after),ci_after_f1_pct=pct(fb),
                ci_delta_f1_pp=pct(fb-fa),fixed=pick((a!=y)&(b==y)),regressed=pick((a==y)&(b!=y)),
                remaining_fp=pick(b&~y),remaining_fn=pick(~b&y),missing=pick(np.array([new[i]['status']=='not_served' for i in ids])))

def main():
    manifest=read(base/'manifest.json')
    assert all(sha(base/f)==h for f,h in manifest['metrics_sha256'].items())
    inputs=read(out/'inputs.json')
    previous=read(base/'inputs.json')
    assert all(inputs[f]==h for f,h in previous.items() if not f.endswith('.py'))
    metrics=dict(seed=20261227,bootstrap=10000,method='percentile paired by ID; exploratory, no adjustment for correlation, training overlap, sampling bias or model selection')
    for key in ('a2','stream'):
        def load(folder):
            return [x for x in read(folder/(key+'.json'))['rows'] if 'is_real_flood' in x]
        old,new=load(base),load(out)
        metrics[key]=paired(old,new)
        assert len(new)==200
        if key=='stream':
            metrics['visible_roots']=[dict(roots=sum(x['on_map'] for x in rows),
                confirmed_false=sum(x['on_map'] and x['status']=='confirmed' and not x['is_real_flood'] for x in rows),
                visible_negative=sum(x['on_map'] and not x['is_real_flood'] for x in rows)) for rows in (old,new)]
            metrics['rejected_all_roots']=[sum(x['on_map'] and x['status']=='rejected' for x in read(folder/'stream.json')['rows']) for folder in (base,out)]
            metrics['all_member_alerts']=summarize([dict(x,status='confirmed' if x['in_alert_cluster'] else 'not_served') for x in new])
            metrics['geo_errors']=[x for x in read(out/'stream.json')['rows'] if 'gold_level' in x and (x['level']!=x['gold_level'] or x.get('road_ok')==False or x.get('ward_ok')==False)]
    def extra(version):
        return [dict(x,is_real_flood=x['label']) for x in read(out/('extra_'+version+'.json')) if x['label'] is not None]
    metrics['exploratory']=paired(extra('before'),extra('after'))
    save('paired.json',metrics)
    for key in ('a2','stream','exploratory'):
        obj=metrics[key]
        print(key,obj['ci_after_f1_pct'],obj['ci_delta_f1_pp'],len(obj['fixed']),obj['regressed'],obj['after']['confirmed'])
    print(metrics['visible_roots'],metrics['rejected_all_roots'],metrics['all_member_alerts']['confirmed'])

if __name__=='__main__':main()
