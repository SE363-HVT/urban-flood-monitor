"""Run from repository root with PYTHONPATH set to it. RN_OUT must be a fresh directory.
The offline evaluation function disables HTTP, so re-enable it inside this process only.
Replay archived posts as text (the simulation fast path). Never send social URLs to the AI.
"""
import json, os, time, hashlib, tempfile, shutil, urllib.request, math
from pathlib import Path
from collections import Counter
from unittest.mock import patch
from scripts.eval import evaluate_veracity_logreg as ev
from scripts import evaluate_geolocation as geo

out = Path(os.environ['RN_OUT'])
source = Path('results/v2_experiments')
url = "http://127.0.0.1:8001/api/v1/predict-multimodal"
def read(path):
    return json.loads(path.read_bytes())
def save(name, obj):
    with (out/name).open('x', encoding='utf8') as handle:
        json.dump(obj, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
def health():
    with urllib.request.urlopen('http://127.0.0.1:8001/health', timeout=8) as resp:
        data=json.load(resp)
    assert len(data['models'])==4 and set(data['models'].values())=={'active'}
    return data
def audit(kind):
    rows=[json.loads(s) for s in Path(f'data/audit/{kind}_eval_200.jsonl').read_bytes().splitlines()]
    assert len(rows)==len(set(x['id'] for x in rows))==200
    return rows
def score(rows, predicate):
    c=Counter((r['is_real_flood'], bool(predicate(r))) for r in rows)
    tp,fp,tn,fn=c[1,True],c[0,True],c[0,False],c[1,False]
    return dict(tp=tp,fp=fp,tn=tn,fn=fn, precision_pct=round(100*tp/max(1,tp+fp),2),
        recall_pct=round(100*tp/(tp+fn),2),f1_pct=round(200*tp/(2*tp+fp+fn),2),
        accuracy=geo.wilson_ci(tp+tn,len(rows)))
def summarize(rows):
    return dict(confirmed=score(rows,lambda x:x['status']=='confirmed'),
        confirmed_or_suspect=score(rows,lambda x:x['status'] in ('confirmed','suspect')),
        status_counts=dict(Counter(x['status'] for x in rows)))
def files():
    paths=[*source.glob('*.json'),*source.glob('*.md'),*source.glob('*.txt'),
           *Path('data/audit').glob('*_eval_200.jsonl'),Path('core/gazetteer.py'),Path('core/road_geometry.py'),
           Path('pipeline/incident_score.py'),Path('pipeline/veracity_checker.py'),Path('pipeline/event_processor.py'),Path('bigdata/ai_service/ai_microservice.py'),
           Path('scripts/eval/evaluate_veracity_logreg.py'),Path('scripts/evaluate_geolocation.py')]
    return {p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}
def main():
    h=health()
    before=files()
    save('inputs.json',before)
    rows=list(geo.review_rows(audit('geolocation')))
    result=geo.evaluate(rows,Path('data/osm_named_roads.sqlite3'))
    orig=read(source/'geolocation_200_ci.json')['candidate']
    save('a1.json',dict(health=h,scope='GIS only; AI up, not used by GIS',
        metrics=result['metrics_95ci'], predictions=result['predictions'],
        same_predictions_as_locked=(json.loads(json.dumps(result['predictions']))==orig['predictions'])))
    print('A1',result['metrics_95ci'],flush=True)
    captured=[]
    class Online(ev.CachedVeracityChecker):
        def verify_event(self,event,reference_time=None):
            ev.vc_mod.AI_MICROSERVICE_URL=url
            res=super().verify_event(dict(event,crawler_source='simulation_replayer'),reference_time)
            v=res['veracity']
            c=v['content_check']
            captured.append(dict(**v["component_scores"],policy=v["decision_policy"],status=v['status'], confidence=v['confidence_score'],
                scoring_model=v.get('scoring_model'), source=c['source'], branch=c.get('branch'),
                elapsed_ms=c.get('elapsed_ms'),fallback=c.get('fallback_reason'),triplets=len(c.get('triplets',[]))))
            return res
    labels=audit('veracity')
    with tempfile.TemporaryDirectory() as d, patch.object(ev,'CachedVeracityChecker',Online), patch.object(ev.vc_mod,'AI_MICROSERVICE_URL',url):
        cache=Path(d)/'weather.json'
        shutil.copyfile(source/'.open_meteo_cache.json',cache)
        # The original function orders rows by time and returns them in label order.
        # Record each service response under the evaluation ID at event construction.
        raw=ev.build_raw_event
        ids=[]
        def build(rec,plat,tf,eval_id,ts):
            ids.append(eval_id)
            return raw(rec,plat,tf,eval_id,ts)
        with patch.object(ev,'build_raw_event',build):
            items,met=ev.extract_features_chronological(labels,Path('data/raw/episodes'),cache)
    assert len(captured)==len(set(ids))==len(ids)==200
    calls=dict(zip(ids,captured))
    prior={r['id']:r for r in read(source/'veracity_logreg_200.json')['per_item_features']}
    rows=[]
    for item in items:
        old=prior[item['id']]
        assert old['is_real_flood']==item['is_real_flood'] and old['text_snippet']==item['text_snippet']
        call=calls[item['id']]
        assert call['status']==item['handcrafted_status']
        rows.append({**{k:item[k] for k in ('id','is_real_flood','subtype','platform','content_score','weather_score','consensus_score','evidence_count','geo_precision')},**call,'offline_status':old['handcrafted_status']})
    lat=sorted(r['elapsed_ms'] for r in rows if r['elapsed_ms'] is not None)
    summary=dict(health=health(), scope='post-patch fixed coefficients, chronological text replay, no refit; in-sample diagnostic',
        weather=met,sources=dict(Counter(r['source'] for r in rows)),branches=dict(Counter(str(r['branch']) for r in rows)),
        models=dict(Counter(r['scoring_model'] for r in rows)),ai_latency_p95_ms=lat[math.ceil(.95*len(lat))-1] if lat else None,
        offline=summarize([dict(status=x['handcrafted_status'],is_real_flood=x['is_real_flood']) for x in prior.values()]),
        ai=summarize(rows),same_inputs_as_locked={k:sum(x[k]==prior[x['id']][k] for x in rows) for k in ('weather_score','consensus_score','geo_precision')})
    assert before==files()
    print(summary)
    save('a2.json',dict(summary=summary,rows=rows))
if __name__=='__main__':
    main()
