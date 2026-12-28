"""Seeded geographic audit of short, locally anchored texts, separate from the temporal check."""
from sample import *
from functools import lru_cache
read=lru_cache(None)(read)
exclude=set();used=set()
for p in [*Path('data/audit').glob('*_eval_200.jsonl'),*Path('data/processed').glob('geolocation*jsonl')]:
    for l in p.read_text(encoding='utf-8-sig').splitlines():
        r=json.loads(l); used.add((r['source_file'],r['record_index']))
        rec=read(Path(r['source_file']))[r['record_index']]
        t=rec.get(r.get('text_field','text')) or rec.get('title') or rec.get('message') or ''
        exclude.add(norm(t)[:95])
for x in read(here.parent/'ai_integrated_20261227/final/extra_sample.json')['rows']:
    exclude.add(norm(read(Path(x['source']))[x['index']][x['field']])[:95])
pool=[]
for f in sorted(Path('data/raw/episodes').glob('*/*_raw.json')):
    for i,r in enumerate(read(f)):
        if (f.as_posix(),i) in used:continue
        field='title' if f.name=='news_raw.json' else 'text'
        t=(r.get(field) or '').strip()
        if not 25<=len(t)<=175:continue
        if not re.search(r'\b(?:tp\.?\s*hcm|hồ chí minh|sài gòn|thủ đức|vũng tàu|bình dương|thuận an|gò vấp|bình thạnh|nhà bè|quận \d+)\b', t,re.I):continue
        if not re.search(r'ngập|triều cường|nước dâng|lội nước',t,re.I):continue
        key=norm(t)[:95]
        if key in exclude or len(key)<15:continue
        exclude.add(key)
        pool.append(dict(source=f.as_posix(),index=i,field=field,sha=hash_text(t)))
print('pool',len(pool))
rows=random.Random(20261227).sample(pool,150)
for i,r in enumerate(rows,1):r['id']='R%03d'%i
write('geo_draw.json',dict(seed=20261227,pool=len(pool),rows=rows))
