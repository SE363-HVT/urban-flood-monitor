"""Read-only cross-check of the two end-to-end runs, the locked baseline and new evidence."""
import hashlib, json
from pathlib import Path

root=Path(__file__).resolve().parent.parent
baseline=root.parent/'ai_check_20261227'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

assert all(sha(baseline/p)==digest for p,digest in read(baseline/'manifest.json')['metrics_sha256'].items())
assert all(sha(Path(p))==v for p,v in read(root/'hashtag.json')['file_hashes'].items())
assert all(sha(Path(p))==v for p,v in read(root/'final/regression.json')['test_files_sha256'].items())
assert read(root/'consensus_intermediate.json')['future']==33
assert read(root/'final/paired.json')==read(root/'matched/paired.json')
assert read(root/'final/extra_after.json')==read(root/'extra_after.json')
assert read(root/'final/a1.json')['predictions']==read(root/'a1.json')['predictions']
runs=[]
edges=[]
for sub,checked,visible,review in [('final',341,200,28),('matched',354,201,29)]:
    directory=root/sub
    for name in ('a1','a2','inputs','stream_inputs','extra_before','extra_after'):
        assert sha(directory/(name+'.json'))==sha(root/'final'/(name+'.json'))
    assert all(sha(Path(p))==v for p,v in read(directory/'stream_inputs.json').items())
    data=read(directory/'stream.json')
    s=data['summary']
    assert s['a1']['same_level_as_gis']==200 and s['a1']['level']['correct']==194
    assert s['ai']=={'friend_multimodal_ai':354} and s['weather']['True']==checked
    assert s['redis_dashboard_events']==visible and s['review_count']==review
    assert s['hot_count']==visible+review
    assert s['kafka_input']==s['raw_files']==400 and s['delta_rows']==s['hourly_input']==354
    assert s['a2']['all_inputs']['confirmed']==read(directory/'a2.json')['summary']['ai']['confirmed']
    ids={x['id']:x for x in data['rows']}
    assert len(ids)==400 and not any(x['on_map'] and x['status']!='confirmed' for x in ids.values())
    assert not any(x['on_map'] and x['review_root'] for x in ids.values())
    assert not any((x['on_map'] or x['review_root']) and x['status']=='rejected' for x in ids.values())
    runs.append(ids)
    e=read(directory/'consensus.json')['edges_seconds']
    assert len(e)==96 and all(0<=delay<=3600 for a,b,delay in e)
    edges.append(sorted(e))
assert edges[0]==edges[1]
assert sorted(k for k in runs[0] if runs[0][k]['status']!=runs[1][k]['status'])==['GEO_054','GEO_094','GEO_180']
assert all(runs[0][k]['in_alert_cluster']==runs[1][k]['in_alert_cluster'] for k in runs[0] if k.startswith('VER_'))
print('OK. Baseline, input hashes, 400 IDs, map and review, 96 causal links, A1/A2 and weather controls.')
