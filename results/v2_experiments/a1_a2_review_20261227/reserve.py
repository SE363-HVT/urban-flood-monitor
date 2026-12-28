"""Independent of A2 labels by time and text. Match neither the 40 reviews nor the 150 extra geo texts."""
from sample import *
from scripts.eval.evaluate_veracity_logreg import parse_timestamp
from functools import lru_cache
read=lru_cache(None)(read)
excluded=set()
days=set()
texts=set()
urls=set()
def block(f,i,k):
    r=read(Path(f))[i]
    excluded.add((f,i))
    texts.add(norm(r.get(k) or r.get('text') or r.get('title')))
    url=r.get('webVideoUrl') or r.get('url')
    if url:urls.add(url.split('?')[0])
    ts=parse_timestamp(r)
    if ts:
        for j in range(-2,3):days.add((ts+7*3600)//86400+j)
for p in [*Path('data/audit').glob('*_eval_200.jsonl'),*Path('data/processed').glob('geolocation*jsonl')]:
    for line in p.read_text(encoding='utf-8-sig').splitlines():
        r=json.loads(line);block(r['source_file'],r['record_index'],r.get('text_field','text'))
for p in [here/'geo_draw.json',here/'v4/extra_sample.json']:
    for r in read(p)['rows']:block(r['source'],r['index'],r['field'])
for r in read(here/'sample.json')['rows']:texts.add(norm(get(r)))
for l in next(Path('data/processed').rglob('master_v2_clean*jsonl')).read_text(encoding='utf8').splitlines():
    texts.add(norm(json.loads(l)['text']))
known=[(v,sig(v)) for v in texts if len(v)>=20]
pool=[]
stats=collections.Counter()
for f in sorted(Path('data/raw/episodes/historical_archive').glob('*_raw.json')):
    for i,r in enumerate(read(f)):
        if (f.as_posix(),i) in excluded:continue
        ts=parse_timestamp(r)
        if not ts or (ts+7*3600)//86400 in days:continue
        field='title' if f.name=='news_raw.json' else 'text'
        t=(r.get(field) or '').strip()
        if not 30<=len(t)<=260 or not re.search(r'ngập|triều cường|nước dâng|lội nước|thất thủ',t,re.I):continue
        stats['eligible']+=1
        v=norm(t)
        url=(r.get('webVideoUrl') or r.get('url') or '').split('?')[0]
        if len(v)<20 or v in texts or (url and url in urls):continue
        a=sig(v)
        if any((min(len(v),len(u))>=30 and (v in u or u in v)) or
              (min(len(a),len(b))>=5 and len(a&b)>=.75*min(len(a),len(b))) for u,b in known):continue
        known.append((v,a));texts.add(v);urls.add(url)
        pool.append(dict(source=f.as_posix(),index=i,field=field,timestamp=ts,sha=hash_text(t),platform=f.name.split('_')[0]))
random.Random(27122026).shuffle(pool)
rows=pool[:100]
for i,r in enumerate(rows,1):r['id']='ARC_%03d'%i
print(stats,len(pool),len(rows))
write('reserve.json',dict(seed=27122026,eligible=stats['eligible'],pool=len(pool),rows=rows))
