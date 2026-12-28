from sample import *
from scripts.eval.evaluate_veracity_logreg import parse_timestamp
from functools import lru_cache
read=lru_cache(None)(read)
here=Path('results/v2_experiments/a1_a2_review_20261227')
used=set(); urls=set()
def block(r):
 x=read(Path(r["source"]))
 if r['index'] is not None:x=x[r['index']]
 used.add(norm(x[r["field"]]))
 u=x.get('url') or x.get('webVideoUrl')
 if u:urls.add(u.split('?')[0])
for f in ['sample','reserve','geo_draw','v5/extra_sample']:
 for r in read(here/(f+'.json'))['rows']:block(r)
for p in [*Path('data/audit').glob('*_eval_200.jsonl'),*Path('data/processed').glob('geolocation*jsonl')]:
 for l in p.read_text('utf-8-sig').splitlines():
  r=json.loads(l);block(dict(source=r['source_file'],index=r['record_index'],field=r.get('text_field','text')))
master={norm(json.loads(l)['text']) for l in next(Path('data/processed').rglob('master_v2_clean*jsonl')).read_text('utf8').splitlines()}
pool=[]
for p in sorted(Path('data/raw/episodes').glob('*/*_raw.json')):
 for i,r in enumerate(read(p)):
  field='title' if p.name=='news_raw.json' else 'text'
  t=(r.get(field) or '').strip()
  if not 25<=len(t)<=115 or not re.search('ngập|triều cường|lội nước|thất thủ',t,re.I):continue
  v=norm(t);ts=parse_timestamp(r);u=(r.get('url') or r.get('webVideoUrl') or '').split('?')[0]
  if not ts or len(v)<17 or (u and u in urls) or v in master or any(v in z or (len(z)>22 and z in v) for z in used):continue
  if any(len(sig(v))>=5 and len(sig(v)&sig(z))>=0.8*len(sig(v)) for z in used if len(z)>20 and v[:7]==z[:7]):continue
  used.add(v);urls.add(u)
  pool.append(dict(source=p.as_posix(),index=i,field=field,timestamp=int(ts),sha=hash_text(t),platform=p.name.split('_')[0]))
random.Random(28122026).shuffle(pool)
print(len(pool),collections.Counter(x['platform'] for x in pool))
rows=pool[:240]
for i,x in enumerate(rows):x['id']='DEC_%03d'%(i+1)
