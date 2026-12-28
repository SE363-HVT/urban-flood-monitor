"""Independent ledger check after stream_ai.py. Pass its isolated workspace directory."""
from replay_ai import read, save, out, files, ev, summarize
import json, os, sys, redis
from collections import Counter
from pathlib import Path
from unittest.mock import patch

def main(root):
    d=root/'data'
    lake=d/'lakehouse'
    src=read(out/'stream.json')
    kafka=sum(x['input'] for x in src['summary']['progress'])
    raw=[read(f) for f in (lake/'raw_reports').rglob('*.jsonl')]
    records=[read(f) for f in (lake/'flood_events').rglob('report-*.jsonl')]
    ids={x['id'] for x in raw}
    assert kafka==len(ids)==len(raw)==400 and ids=={x['id'] for x in src['rows']}
    delta=lake/'delta/verified_reports/simulation/_delta_log'
    commits=sorted(delta.glob('[0-9]*.json'))
    count=0
    for f in commits:
        for action in map(json.loads,f.read_bytes().splitlines()):
            assert 'remove' not in action
            if 'add' in action:
                obj=action['add']
                assert (delta.parent/obj['path']).stat().st_size==obj['size']
                count+=json.loads(obj['stats'])['numRecords']
    cp=lake/'_checkpoints/structured_flood/simulation/query/commits'
    assert len(commits)==len(list(cp.glob('[0-9]*')))==4
    assert count==len(records)==len({x['report_version'] for x in records})==src['summary']['hourly_input']==353
    cache=redis.Redis(host='127.0.0.1',port=16379,decode_responses=True)
    saved=read(d/'live_stream_state.json')['events']
    assert {x['canonical_id'] for x in saved}==set(cache.zrange('flood:timeline:zset',0,-1))==set(cache.zrange('flood:geo:index',0,-1))
    assert all(json.loads(cache.get('flood:event:'+x['canonical_id']))['veracity']==x['veracity'] for x in saved)
    seen={x['id']:x for x in records}
    assert set(seen)=={x['id'] for x in src['rows'] if x['persisted']}
    assert len(saved)==src['summary']['redis_dashboard_events']
    assert all(x['veracity']['content_check']['source']=='friend_multimodal_ai' for x in records)
    # Counterfactual only: reuse the very same weather, concurrent consensus and routing.
    # Change only the semantic content score, leaving the AI triplets available for display.
    control=[]
    checker=ev.vc_mod.VeracityChecker()
    with patch.object(ev.vc_mod,'AI_MICROSERVICE_URL','offline://disabled'):
        for row in src['rows']:
            if 'is_real_flood' not in row:continue
            x=seen.get(row['id'])
            status='not_served'
            if x:
                v=x['veracity']
                s=v['component_scores']
                c=checker.evaluate_content_ai(x)['content_score']
                p=round(ev.vc_mod.compute_calibrated_veracity_probability(c,s['weather_score'],s['consensus_score']),2)
                status=('rejected' if c<=.20 else 'confirmed' if p>=.75 or v['evidence_count']>=3 else
                        'suspect' if p>=.50 else 'unverified' if p>=.35 else 'rejected')
            control.append(dict(id=row['id'],is_real_flood=row['is_real_flood'],status=status))
    original=out.parent if out.name=='repeat' else out
    assert files()==read(original/'inputs.json')
    assert read(out/'a1.json')['predictions']==read(original.parent/'geolocation_200_ci.json')['candidate']['predictions']
    checks=dict(kafka=kafka,raw_unique=len(ids),delta_unique=count,delta_commits=len(commits),
                hourly_input=src['summary']['hourly_input'],verified_redis_geo_timeline_file=len(saved),
                ai_in_records=len(records),unchanged_hashed_inputs=True,a1_serialized_predictions_equal=True,
                a2_negative_confirmed_roots_on_map=sum(x.get('is_real_flood')==0 and x['status']=='confirmed' and x['on_map'] for x in src['rows']),
                control_only='rescore of saved feature vectors without changing routing/AI outputs, not a deployed change',
                simulated_semantic_content=summarize(control))
    print(checks)
    save('integrity.json',dict(checks=checks,simulated_rows=control))
if __name__=='__main__':main(Path(sys.argv[1]))
