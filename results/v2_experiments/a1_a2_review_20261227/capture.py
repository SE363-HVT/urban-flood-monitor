from sample import *
import sys
from pipeline.event_processor import clean_stream_text
root=Path(sys.argv[1])
cohort=sys.argv[2]
db=[read(x) for x in (root/'data/lakehouse/flood_events').rglob('report-*.jsonl')]
rows=read(here/cohort/'stream.json')['rows']
assert {x['id'] for x in db}=={r['id'] for r in rows if r['persisted']}
sample={x['id']:x for x in read(here/('sample.json' if cohort=='later' else 'reserve.json'))['rows']}
features=[]
for x in db:
    t=get(sample[x['id']])
    original=t
    t=clean_stream_text(t) or t.strip()
    assert t==x['text'],(x['id'],t[:25],x['text'][:25])
    features.append(dict(id=x['id'],cleaned=(t!=original),text_sha256=hash_text(t),location={k:v for k,v in x['location'].items() if k in ('lat','lon','precision','ward','street','type','cause')},
                        create_time=x['create_time'],historical_timestamp=x['historical_timestamp'],tidal=x['veracity']['is_tidal_point'],
                        weather={k:v for k,v in x['veracity']['weather_check'].items() if k!='elapsed_ms'}))
write(cohort+'/features.json',features)
