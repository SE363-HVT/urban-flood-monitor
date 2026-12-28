import json
from pathlib import Path
def audit(root, final=False):
    events=[json.loads(f.read_bytes()) for f in (root/'data/lakehouse/flood_events').rglob('report-*.jsonl')]
    times={r['canonical_id']:r['create_time'] for r in events}
    edges=[(r['canonical_id'],ref,times[r['canonical_id']]-times[ref]) for r in events for ref in r['veracity']['correlated_event_ids']]
    if final:assert all(0<=delta<=3600 for a,b,delta in edges)
    return dict(total=len(edges),future=sum(delta<0 for a,b,delta in edges),edges_seconds=edges)
