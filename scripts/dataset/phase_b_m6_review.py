"""Local M6 review only. No release or human decisions."""
from scripts.dataset.phase_b_pack import *
from scripts.dataset.phase_b_release import rank, mixes
from core.gazetteer import STREET_HOTSPOTS
from collections import defaultdict
import tempfile, csv

dest=work/'m6_review_v1'
pilot={m:load(work/'release_v1'/(m+'.json')) for m in names}
rng=random.Random(42)
def make(s,source):
    x=[]; spans=[]
    for chunk in s.split('|'):
        if not chunk.startswith('@'):
            x.extend(chunk.split());continue
        words=chunk[1:].split()
        spans.append(list(range(len(x),len(x)+len(words))))
        x.extend(words)
    return dict(text=' '.join(x),source=source,labels=[[spans[i],spans[i+1],pol] for i,pol in zip(range(0,len(spans),2),polarities)])
def triple(x,lab):
    a,o,p=lab
    return phrase(x,a),phrase(x,o),p
def m4():
    global polarities
    fam=[]
    for k in [0,2,4,6,8,9,10,11,12,14,16,18,19,20,22,24,26,27,28,30,32,33,34,36,38,40,42,43,46,49,50,52,54,56,58,60,62,65,67,69,72,74,77,78,80,82,86,88,90,92,94,96,97,98,99,100,102,104,106,107,108,114,117,119,122,124]:
        r=pilot['m4'][k]; i=r['source']
        a,o,p=triple(r['text'].split(),r['labels'][0])
        assert (a,o,p) in [triple(t[i],lab) for lab in g[i]],(i,a,o,p)
        A='|@'+a+'|'; O='|@'+o+'|';polarities=[p]
        if k in [50,72]:
            forms=['Cho mình hỏi đường A O','Có ai biết đường A O','Mọi người xem giúp đường A O','Ai vừa qua đường A cho hỏi O']
        elif k in [56,58,60,62,98,99]:
            forms=['Liệu khu vực A có O khi mưa kéo dài không','Nếu mưa lớn thì A có O như lần trước không','Có ai biết A có O lúc triều lên không','Mọi người có thấy A O sau trận mưa không']
        elif k in [65,67,69,80,114,117]:
            forms=['Tại A vẫn còn O','Bản tin lưu ý O tại A','Các vùng trũng ở A có O','Người dân A cần đề phòng O']
        elif k in [82,86,88,90,92,94,96,97]:
            subj=('mực nước tại ' if k in [86,88,96] else 'mực nước trên ' if k==90 else '')+'A'
            forms=[s.replace('A',subj) for s in ['Dự báo A O','Theo bản tin thủy văn , A O','Số liệu quan trắc cho thấy A O','Bản tin mới cho biết A O']]
        elif p=='NEU':
            subj=('đường ' if k in [52,54] else 'một số tuyến đường ở ' if k in [77,78,122] else '')+'A'
            forms=[s.replace('A',subj) for s in ['Theo dự báo , A O','Bản tin cho biết A O','Người dân cần lưu ý vì A O','Cơ quan chuyên môn nhận định A O']]
        elif k in [0,12,20,22,28,30,34,36,40,100]:
            subj={0:'một số hẻm ở ',12:'đoạn đường trũng ở ',30:'đường ',34:'khu dân cư ven '}.get(k,'')+'A'
            forms=[s.replace('A',subj) for s in ['Theo bà con , A O','Nghe tin A O','Cư dân cho biết A O','Theo thông tin mới , A O']]
        else:
            subj=('đường ' if k in [106,107] else '')+'A'
            forms=[s.replace('A',subj) for s in ['Người dân đề nghị O tại A','Địa phương ưu tiên O ở A','Nhiều ý kiến đề xuất O tại A','Cư dân mong sớm triển khai biện pháp O ở A']]
        if k in [102,104,106,107]:
            forms=[s.replace('A',subj) for s in ['Người dân đề nghị O tại A','Địa phương yêu cầu O ở A','Cư dân mong chính quyền O tại A','Các đơn vị cần O ở A']]
        if k==100:forms=['Theo kế hoạch , A O','Thành phố thông báo A O','Bản tin cho biết A O','Theo đề án mới , A O']
        q=k in [50,72,56,58,60,62,98,99]
        times='Sáng nay/Chiều nay/Tối qua/Đầu giờ sáng/Trưa nay/Chiều qua/Từ sáng sớm/Đầu giờ chiều/Cuối ngày hôm qua/Đêm qua/Sáng hôm qua/Hôm nay/Hôm qua/Tối nay'.split('/')
        if q: times='Sáng nay/Chiều nay/Tối nay/Giờ tan tầm/Lúc này/Hiện giờ/Trưa nay/Tầm trưa/Chiều nay lúc tan học/Đầu giờ sáng/Ngay bây giờ/Tầm sáu giờ/Vào giờ cao điểm/Khoảng năm giờ chiều'.split('/')
        rows=[]
        for form in forms:
            for time in times:
                s=form[0].lower()+form[1:]
                s=time+' , '+s.replace('A',A).replace('O',O)+(' ?' if q else ' .')
                row=make(s,i)
                if form.index("O")<form.index("A"):row["labels"][0][:2]=row["labels"][0][1::-1]
                assert triple(row['text'].split(),row['labels'][0])==(a,o,p)
                rows.append(row)
        rng.shuffle(rows);fam.append(rows)
    return [r for batch in zip(*fam) for r in batch]
def m5():
    global polarities
    roads=sorted({h['street'][0].lower()+h['street'][1:] for h in STREET_HOTSPOTS if h.get('street','').startswith('Đường ') and all(w.isalpha() for w in h['street'].split())})
    ops={
    'NEG':'ngập/ngập sâu/ngập nặng/ngập nước/ngập cả hai làn/ngập tới mắt cá/ngập sát vỉa hè/ngập đến đầu gối/ngập gần nửa bánh xe/ngập suốt một đoạn dài/ngập từ sáng/ngập quá nửa bánh xe/ngập trở lại',
    'POS':'hết ngập/không ngập/đã hết ngập/không còn ngập/nước rút/nước rút nhanh/nước rút hết/đã hết ngập hoàn toàn/nước rút gần hết/nước rút từ sớm/đã thông thoáng/không còn ngập như trước',
    'NEU':'có thể ngập/có nguy cơ ngập/có thể ngập sâu/có thể ngập trở lại/có khả năng ngập/có thể ngập cục bộ'}
    prefix='Sáng nay/Chiều qua/Tối qua/Sau cơn mưa/Ngay giờ tan tầm/Lúc tôi đi làm về/Vừa nãy/Trên đường về nhà/Lúc đưa con đi học/Theo người dân địa phương/Khi trời vừa tạnh/Khoảng bảy giờ sáng/Theo ghi nhận tại chỗ/Đầu giờ chiều/Theo tin bà con báo'.split('/')
    tails='gần ngã tư/ở đoạn sát khu dân cư/ở khúc cua/đoạn gần trạm xe buýt/ở đoạn giữa tuyến/gần lối vào hẻm/phía trước dãy cửa hàng/ở đoạn thấp nhất/gần chỗ quay đầu xe/ở đoạn gần quán ăn'.split('/')
    empty=[]
    for a in 'Sáng nay/Chiều nay/Cuối tuần này/Đầu giờ chiều/Hôm qua/Lúc tan học/Tối nay/Trưa nay'.split('/'):
        for v in 'tôi ghé mua bánh mì/chị tôi đón con/bạn mình chờ xe buýt/ba tôi mua báo/mẹ tôi mua trái cây/nhóm sinh viên chụp ảnh/mấy bạn trẻ hẹn nhau'.split('/'):
            for loc in 'gần cổng trường/ở đầu hẻm/trước nhà sách/bên cạnh công viên/gần bưu điện'.split('/'):
                empty.append(a+' '+v+' '+loc+' .')
    rng.shuffle(empty)
    for i in range(3200):
        a,b=rng.sample(roads,2)
        polarities=[]
        def clause(p,road):
            polarities.append(p)
            op=rng.choice(ops[p].split('/'))
            return ('trên ' if op.startswith('nước') else '')+'|@'+road+'|'+(' , ' if op.startswith('nước') else ' ')+'|@'+op+'|'
        if i%25<2:s=empty.pop()
        elif i%5==2:
            p,q=rng.sample(['NEG','POS'],2)
            s=rng.choice(prefix)+' , '+clause(p,a)+' , còn '+clause(q,b)+' .'
        elif i%5==3:
            s=rng.choice(['Nếu mưa kéo dài','Khi triều lên','Theo dự báo','Nếu mưa lớn trở lại','Vào giờ tan tầm','Tối nay'])+' , '+clause('NEU',a)+' '+rng.choice(tails)+' .'
        else:
            s=rng.choice(prefix)+' , '+clause(rng.choice(['NEG','POS']),a)+' '+rng.choice(tails)+' .'
        yield make(s,'M6-G'+str(i+1))

def m3():
    for r in load(dest/'m3_inference.json'):
        i=r['source']
        (a,o,p),=g[i]
        assert set(r['mask']).isdisjoint(a+o)
        y=r['text'].split()
        assert len(y)==len(t[i]) and phrase(y,o)==phrase(t[i],o)
        r['labels']=[[list(a),list(o),p]]
        yield r

def variants():
    # Keep a limited number of time-only variants. Combine two distinct
    # original training labels for the rest, preserving every token span.
    rows=m4()
    for j,r in enumerate(rows):
        if j<66*18:
            yield r
            continue
        w=r['text'].split()
        a,o,p=r['labels'][0]
        if w[-1]=='?':
            yield r
            continue
        while True:
            other=rng.choice(rows)
            v=other['text'].split()
            b,c,q=other['labels'][0]
            if v[-1]=='?':continue
            if norm(phrase(w,o))==norm(phrase(v,c)):continue
            if norm(phrase(w,a)) in ['tphcm','tphồchíminh','sàigòn'] and norm(phrase(v,b)) in ['tphcm','tphồchíminh','sàigòn']:continue
            if norm(phrase(w,a))==norm(phrase(v,b)):continue
            break
        start=v.index(',')+1
        left=w+rng.choice(['Trong khi đó ,','Ở một diễn biến khác ,','Cùng lúc ,','Ngoài ra ,']).split()
        delta=len(left)-start
        yield dict(text=' '.join(left+v[start:]),source=r['source'],second=other['source'],
            labels=[r['labels'][0],[[k+delta for k in b],[k+delta for k in c],q]])

def build_review():
    if (dest/"review.json").exists():raise FileExistsError("Preserve the previous review")
    assert all(digest(Path(p))==h for p,h in load(work/'SHA256.json').items())
    order,scores=rank(pilot,work/'dev_from_hung',['phobert_base_v2','bartpho_syllable'])
    assert order[:3]==['m5','m4','m3']
    targets=dict(m3=1834,m4=2752,m5=2752)
    pools={};allrows=[];stats={}
    seen=set()
    hist={norm(r['text']) for m in targets for r in load(work/(m+'.json'))}
    def grams(s):return {s[i:i+5] for i in range(len(s)-4)}
    held=[grams(norm(l.split('####')[0])) for split in ['dev','test'] for l in (m0/(split+'_triplets.txt')).read_text('utf8').splitlines()]
    index=defaultdict(list)
    for i,h in enumerate(held):
        for gram in h:index[gram].append(i)
    def near(s):
        z=grams(s)
        counts=Counter(i for a in z for i in index[a])
        return any(n*5>=4*(len(z)+len(held[i])-n) for i,n in counts.items())
    for m,gen in [('m3',m3),('m4',variants),('m5',m5)]:
        selected=pools[m]=[]
        why=Counter()
        rows=list(gen())
        for j,r in enumerate(rows):
            r.update(id=m.upper()+'-'+str(j+1).zfill(4),method=m,configs=[])
            x=r['text'].split()
            key=norm(r['text'])
            for k,lab in enumerate(r['labels']):
                a,o,p=lab
                assert all(idx==list(range(idx[0],idx[-1]+1)) and 0<=idx[0]<=idx[-1]<len(x) for idx in [a,o])
                assert set(a).isdisjoint(o) and p in ('NEG','POS','NEU')
                if m=='m4':
                    i=r['second' if k else 'source']
                    assert triple(x,lab) in [triple(t[i],l) for l in g[i]]
            reason=''
            if m=='m3' and 'cuồn cuộn hai trên' in r['text']:reason='Câu nguồn sai ngữ pháp'
            elif key in fixed:reason='Trùng câu thật'
            elif key in hist:reason='Đã có ở vòng trước'
            elif key in seen:reason='Lặp câu trong đợt này'
            elif near(key):reason='Gần trùng dev hoặc test'
            elif m=='m5' and not verify5(r):reason='Quy tắc và nhãn khác nhau'
            elif '#' in r['text'] or any(',' in phrase(x,o) for a,o,p in r['labels']):reason='Ký tự phân cách'
            elif re.search(r'\d{7,}|https?://|@',r['text']):reason='Thông tin liên hệ'
            seen.add(key)
            r.update(reason=reason)
            if reason:why[reason]+=1
            elif len(selected)<targets[m]:selected.append(r)
            allrows.append(r)
        stats[m]=dict(total=len(rows),passed=len(rows)-sum(why.values()),used=len(selected),reject=why,ks=ks(selected),parents=len({r['source'] for r in selected}) if m!='m5' else None,empty=sum(not r['labels'] for r in selected),multi=sum(len(r['labels'])>1 for r in selected))
        print(m,stats[m],flush=True)
        assert len(selected)==targets[m]
    configs={}
    lookup={r['id']:r for r in allrows}
    with tempfile.TemporaryDirectory() as td:
        for name,status,sample in mixes(pools,order):
            print(name,status,flush=True)
            assert 'blocked' not in status
            for r in sample:lookup[r['id']]['configs'].append(name)
            configs[name]=dict(status=status,counts=Counter(r['method'] for r in sample),check=package(name,sample,Path(td)),ids=[r['id'] for r in sample])
    assert sum(bool(r['configs']) for r in allrows)==7338
    dump(dest/'rows.json',allrows)
    audit=random.Random(42).sample([r['id'] for r in allrows],100)
    dump(dest/'review.json',dict(state='pending',dev=scores,stats=stats,configs=configs,rows_sha256=digest(dest/'rows.json'),audit=audit))
    with (dest/'tat_ca_cau.csv').open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f)
        wr.writerow(['ID','Câu','Địa điểm → mô tả → nhãn','Đề xuất','Lý do loại','Nguồn','Cấu hình'])
        for r in allrows:
            wr.writerow([r['id'],r['text'],' / '.join(' → '.join(triple(r['text'].split(),l)) for l in r['labels']), 'Chọn' if r['configs'] else 'Loại' if r['reason'] else 'Dự phòng',r['reason'],str(r['source'])+(' + '+str(r['second']) if 'second' in r else ''),' '.join(r['configs'])])
if __name__=='__main__': build_review()
