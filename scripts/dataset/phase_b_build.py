"""Build review candidates only. Run from repository root with PYTHONPATH=."""
import re,json,random,sys,hashlib,subprocess,shutil
from pathlib import Path
from collections import Counter
from scipy.stats import ks_2samp
from scripts.eval.error_analysis_aste import load_semeval_file
m0=Path('data/processed/aste_frozen_v2_real_only')
m1=m0.with_name('aste_frozen_v2_ablation_expert')
work=Path('results/v2_experiments/phase_b')
src=Path(__file__).parent
def load(p):return json.loads(p.read_bytes())
def dump(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=1)+'\n','utf8')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',s.casefold())
def phrase(x,a):return ' '.join(x[k] for k in a)
def rowtext(r):
    return r['text']+'####'+repr([(list(a),list(o),p) for a,o,p in r['labels']])
def train(r):return r['split']=='train'
t,g=load_semeval_file(m0/'train_triplets.txt')
u,v=load_semeval_file(m1/'train_triplets.txt')
base=[len(o) for row in g for _,o,_ in row]
def ks(rows):
    return float(ks_2samp(base,[len(o) for r in rows for _,o,_ in r['labels']]).statistic)
fixed={norm(l.split('####')[0]) for p in m0.glob('*_triplets.txt') for l in p.read_text('utf8').splitlines()}
def entry(x,labels,source,**meta):
    return dict(text=' '.join(x),labels=labels,source=source,**meta)
def expert():
    prov=[json.loads(l) for l in (m1/'provenance_metadata.jsonl').read_text('utf8').splitlines()]
    return [entry(u[r['line_idx']],v[r['line_idx']],r['record_id']) for r in prov if train(r) and r['source_group']=='synthetic_expert']
def minimal():
    long=['đã hết ngập','không còn ngập','đã khô ráo trở lại','đã thoát hết nước','đã hết ngập hoàn toàn','đã không còn bị ngập','đã dần khô ráo trở lại']
    short=['hết ngập','ráo nước','khô ráo']
    for i,(x,row) in enumerate(zip(t,g)):
        if len(row)!=1 or len(x)>30:continue
        a,o,p=row[0]
        text=' '.join(x)
        if (p!='NEG' or x[o[0]].lower()!='ngập' or a[-1]+1!=o[0]
            or re.search(r'hỗn loạn|kiến nghị|rối loạn|shipper|nguyên nhân|trên đ$|may là|lênh láng|cuồn|dòn$|Nhân Tạo|Mưa quận|triều cường ở|tất bật|đã thấy|bì bõm|hỗn loạn|hàng loạt|thiệt hại|mắc kẹt|nghiêm trọng|cảnh báo|cứu|do ảnh hưởng|khốn|bất lực|khiến|gây|#|http|\d{4}|chết máy|chìm|lội|do mưa|vì mưa|clip|như sông|không thể|phải|\?|nước dâng|mưa lớn làm',text,re.I)
            or text.lower().count('ngập')!=1):continue
        tail=' '.join(x[o[-1]+1:])
        if tail and not re.match(r'^(?:[.,!:…]|sau |vào |lúc |từ |ở |tại |trước |rồi|chiều |sáng |trưa |tối |ngày |khi |trên |đoạn |hôm |$)',tail,re.I):continue
        for mode,bank in [('strict',long),('short',short),('warning',['có nguy cơ ngập','có khả năng bị ngập','có thể ngập cục bộ','có nguy cơ ngập sâu'])]:
            op=bank[i%len(bank)].split()
            y=x[:o[0]]+op+x[o[-1]+1:]
            yield entry(y,[(a,list(range(o[0],o[0]+len(op))),'NEU' if mode=='warning' else 'POS')],i,edit=mode)
def marked(method):
    pairs={}
    for i,(x,row) in enumerate(zip(t,g)):
        for a,o,p in row:pairs[(phrase(x,a),phrase(x,o),p)]=i
    for n,line in enumerate((src/f'phase_b_{method}.txt').read_text('utf8').splitlines(),1):
        if line in ('POS','NEG','NEU','EMPTY'):
            pol=line
            continue
        x=re.sub(r'[{}\[\]]','',line).split()
        groups=[]
        for pattern in [r'\{([^}]+)\}',r'\[([^\]]+)\]']:
            indexes=[]
            for m in re.finditer(pattern,line):
                start=len(line[:m.start()].split())
                ix=list(range(start,start+len(m[1].split())))
                assert phrase(x,ix)==m[1]
                indexes.append(ix)
            groups.append(indexes)
        assert len(groups[0])==len(groups[1]) and bool(groups[0])==(pol!='EMPTY')
        labels=[(a,o,pol if j==0 else 'POS') for j,(a,o) in enumerate(zip(*groups))]
        source='LLM-'+str(n)
        if method=='m4':
            a,o,p=labels[0]
            key=(phrase(x,a),phrase(x,o),p)
            if key not in pairs:
                print('unmatched',n,key)
                continue
            source=pairs[key]
        yield entry(x,labels,source,author_line=n)
def verify5(r):
    # Independent lexical checks on the decoded text, without reading the markup.
    x=r['text'].split()
    if not r['labels']:return not re.search('ngập|ngập úng|triều|nước rút',r['text'],re.I)
    forecast=bool(re.search(r'\?|dự báo|cảnh báo|nguy cơ|có thể|dự kiến|có khả năng',r['text'],re.I))
    for a,o,p in r['labels']:
        op=phrase(x,o)
        if len(o)>6 or not set(a).isdisjoint(o):return False
        relief=bool(re.search('rút|ráo|nước xuống|chống ngập|hết ngập|không (?:còn )?ngập|thoát|giảm ngập|thông thoáng|khơi thông|ít hơn|xử lý xong',op))
        negative=bool(re.search('ngập|chết máy|chìm|tràn',op))
        inferred='NEU' if forecast else 'POS' if relief else 'NEG' if negative else None
        if p!=inferred:return False
    return True
def build():
    pools={}
    ex=expert()
    print('M1 raw',len(ex),ks(ex))
    rng=random.Random(42)
    raw=list(minimal())
    pools['m1']=ex
    pools['m2']=[r for r in raw if r['edit']!='short']
    rng.shuffle(pools['m2'])
    pools['m2_short']=[dict(r) for r in pools['m2']]
    alt={r['source']:r for r in raw if r['edit']=='short'}
    for j,r in enumerate(pools['m2_short']):
        if j%2==0 and r['edit']=='strict':pools['m2_short'][j]=alt[r['source']]
    pools['m3']=[]
    for r in load(work/'m3_inference.json'):
        i=r['source'];x=r['text'].split();a,o,_=g[i][0]
        assert len(x)==len(t[i]) and phrase(t[i],o)==phrase(x,o) and phrase(t[i],a)!=phrase(x,a)
        assert set(r['mask']).isdisjoint(a+o)
        if re.search(r'Gò Vấp|Thảo Điền|Tân Bình|Bình Thạnh|Tân Phú|Bình Tân|Dĩ An|Tân Phong|Nhà Bè|đoạn từ|TP Thủ Đức|Thủ Đức|tỉnh |giao (với|lộ)|cầu |\( đoạn|quận|phường|ngã tư|Bình Dương|Đồng Nai|Vũng Tàu|huyện',r['text'],re.I):continue
        pools['m3'].append(dict(r,text=' '.join(x),labels=g[i]))
    pools['m4']=list(marked('m4'))
    generated=list(marked('m5'))
    pools['m5']=[r for r in generated if verify5(r)]
    info={'m1_raw':dict(count=len(ex),ks=ks(ex)),'m5_verifier':dict(total=len(generated),rejected=[r['author_line'] for r in generated if not verify5(r)])}
    for name,candidates in pools.items():
        seen=set(fixed);rows=[]
        for r in candidates:
            x=r['text'].split()
            if name.startswith('m2') and (r['text'].endswith(',') or 'Video : Q.' in r['text']):continue
            if name=='m3' and re.search(r'\bxã |\bấp |Bà Điểm|Hóc Môn|Bình Chánh|Củ Chi|Nhơn Đức|Vĩnh Lộc|Thạnh Mỹ Lợi|ngập trên đ$| [a-zđ]$|nhiều tuyến đường|tỷ đồng|[0-9]ha|vòng xoay|Bến Cát|Thuận An|Tân Uyên',r['text'],re.I):continue
            if norm(r['text']) in seen or '#' in r['text'] or '####' in r['text'] or any(',' in phrase(x,o) for _,o,_ in r['labels']):continue
            seen.add(norm(r['text']));rows.append(r)
        if name=='m1':
            # Keep all multi-opinion examples containing short spans. Downsample excess 4-token examples.
            rng.shuffle(rows)
            rows.sort(key=lambda r:sum(len(o)==4 for _,o,_ in r['labels'])-sum(len(o)<=2 for _,o,_ in r['labels']))
            while len(rows)>100 and ks(rows)>=.24:rows=rows[:-50]
        print(name,len(candidates),len(rows),round(ks(rows),5),Counter(p for r in rows for _,_,p in r['labels']))
        info[name]=dict(n=len(rows),ks=ks(rows),empty=sum(not r['labels'] for r in rows))
        dump(work/(name+'.json'),rows)
    dump(work/'stats.json',info)
if __name__=='__main__':build()
