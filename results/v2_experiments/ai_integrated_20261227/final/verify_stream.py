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
    assert count==len(records)==len({x['report_version'] for x in records})==src['summary']['hourly_input']==src['summary']['delta_rows']
    cache=redis.Redis(host='127.0.0.1',port=16381,decode_responses=True)
    saved=read(d/'live_stream_state.json')['events']
    assert {x['canonical_id'] for x in saved}==set(cache.zrange('flood:timeline:zset',0,-1))
    assert {x["canonical_id"] for x in saved if x["veracity"]["status"]=="confirmed"}==set(cache.zrange("flood:geo:index",0,-1))
    assert all(json.loads(cache.get('flood:event:'+x['canonical_id']))['veracity']==x['veracity'] for x in saved)
    seen={x['id']:x for x in records}
    assert set(seen)=={x['id'] for x in src['rows'] if x['persisted']}
    assert len(saved)==src['summary']['hot_count']
    assert all(x['veracity']['content_check']['source']=='friend_multimodal_ai' for x in records)
    assert not any(x['veracity']['status']=='rejected' for x in saved)
    import hashlib
    current=read(out/'stream_inputs.json')
    assert all(hashlib.sha256(Path(name).read_bytes()).hexdigest()==v for name,v in current.items())
    assert all(current[name]==v for name,v in read(out/'inputs.json').items())
    baseline=read(out.parents[1]/'ai_check_20261227/a1.json')['predictions']
    before={x['id']:x for x in baseline}
    changed=[x['id'] for x in read(out/'a1.json')['predictions'] if before[x['id']]!=x]
    checks=dict(kafka=kafka,raw_unique=len(ids),delta_unique=count,delta_commits=len(commits),
                hourly_input=src['summary']['hourly_input'],verified_redis_geo_timeline_file=len(saved),
                ai_in_records=len(records),unchanged_hashed_inputs=True,a1_changed=changed,
                a2_negative_confirmed_roots_on_map=sum(x.get('is_real_flood')==0 and x['status']=='confirmed' and x['on_map'] for x in src['rows']),
                a2_negative_members=sum(x.get('is_real_flood')==0 and x['in_alert_cluster'] for x in src['rows']))
    from consensus import audit
    evidence=audit(root,final=True)
    save("consensus.json",evidence)
    checks.update(consensus_edges=evidence["total"],future=evidence["future"])
    print(checks)
    save('integrity.json',dict(checks=checks))
if __name__=='__main__':main(Path(sys.argv[1]))
