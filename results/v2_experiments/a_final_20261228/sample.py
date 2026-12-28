"""Select later records without loading the model, old veracity or predicted location."""
import json, hashlib, re, unicodedata, random, collections
from datetime import datetime, timezone, timedelta
from pathlib import Path
here = Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):
    with (here/p).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
def hash_text(t):return hashlib.sha256(t.encode()).hexdigest()
def norm(t):
    t=unicodedata.normalize('NFKD',str(t).lower().replace('đ','d'))
    t=re.sub(r'https?://\S+|#\w+', ' ',t)
    return re.sub('[^0-9a-z]+',' ',''.join(c for c in t if not unicodedata.combining(c))).strip()
def sig(s):
    a=s.split()
    return set(zip(a,a[1:],a[2:]))
def inputs():
    f=Path('data/last_crawled_tiktok.json')
    for i,r in enumerate(read(f)):
        yield f,i,'text',r['createTime'],'tiktok',r.get('webVideoUrl','')
    for p in sorted(Path('data/lakehouse/raw_reports/live').rglob('*.jsonl')):
        r=read(p)
        yield p,None,'text',r['create_time'],r['platform'],r.get('url','')
def get(r):
    raw=read(Path(r['source']))
    row=raw if r['index'] is None else raw[r['index']]
    txt=row[r['field']].strip()
    assert hash_text(txt)==r['sha']
    return txt
if __name__=='__main__':
    old=set(); urls=set()
    for f in sorted(Path('data/raw/episodes').glob('*/*_raw.json')):
        for r in read(f):
            for key in ('title','text','message'):
                if r.get(key):old.add(norm(r[key]))
            for k in ('url','webVideoUrl'):
                if r.get(k):urls.add(str(r[k]).split('?')[0])
    for f in [*Path('data/audit').glob('*_eval_200.jsonl')]:
        for line in f.read_text(encoding='utf8').splitlines():
            r=json.loads(line)
            old.add(norm(read(Path(r['source_file']))[r['record_index']][r['text_field']]))
    for l in next(Path('data/processed').rglob('master_v2_clean*jsonl')).read_text(encoding='utf8').splitlines():
        old.add(norm(json.loads(l)['text']))
    old.discard('')
    known=[(x,sig(x)) for x in old if len(x)>=20]
    stats=collections.Counter()
    rows=[]
    for p,i,field,ts,platform,url in inputs():
        if not 1793466000<=int(ts)<1798304400:continue
        stats['eligible_date']+=1
        raw=read(p); r=raw if i is None else raw[i];text=(r.get(field) or '').strip()
        key=norm(text); tokens=sig(key)
        if len(key)<12:stats['short']+=1;continue
        url=str(url or '').split('?')[0]
        if key in old or (url and url in urls):stats['copy']+=1;continue
        if any((min(len(key),len(v))>=30 and (v in key or key in v)) or
              (min(len(tokens),len(s))>=5 and len(tokens & s)>=.75*min(len(s),len(tokens))) for v,s in known):
            stats['near']+=1;continue
        old.add(key);known.append((key,tokens));urls.add(url)
        rows.append(dict(source=p.as_posix(),index=i,field=field,sha=hash_text(text),timestamp=int(ts),platform=platform))
    random.Random(20261227).shuffle(rows)
    for i,r in enumerate(rows):r['id']='NEW_%03d'%(i+1)
    print(stats,len(rows),collections.Counter(x['platform'] for x in rows))
    write('sample.json',dict(seed=20261227,exclusions=stats,rows=rows))
