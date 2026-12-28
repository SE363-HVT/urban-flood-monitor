"""Draw fixed review batches before any human decision; score only explicit human votes."""
from scripts.dataset.phase_b_pack import *

tips={'m1':'Mẫu chuyên gia đã lọc theo phân phối độ dài.','m2_short':'Giữ đối tượng và phần ngoài cụm mô tả.','m3':'Đổi tên đường cùng số token, giữ chỉ số hai cụm.','m4':'Giữ nguyên văn cặp trong tập huấn luyện và nhãn gốc.','m5':'Qua kiểm tra quy tắc về độ dài, cực tính và vị trí.'}
hints={'GEOGRAPHY_CONTEXT':'Kiểm tra địa danh đi kèm','POLARITY_CONTEXT':'Đối chiếu sắc thái với cả câu','INFRA_PREFIX':'Kiểm tra từ chỉ loại đường hoặc công trình','OPINION_LEFT_CONTEXT':'Xem từ ngay trước cụm mô tả','SHARED_OPINION':'Kiểm tra cụm dùng chung','REJECT_DECISION':'Xác nhận không có bộ ba','SEMANTIC_BOUNDARY':'Kiểm tra biên nghĩa'}
def make():
    samples={}
    for n in names:
        rows=load(work/(n+'.json'))
        path=work/'candidates'/('aste_v2_aug_'+n)/'train_triplets.txt'
        assert path.read_text('utf8').splitlines()[5504:]==[rowtext(r) for r in rows]
        audit=json.loads(subprocess.check_output([sys.executable,'scripts/audit_index_integrity.py',str(path),'--json']))['records'][5504:]
        picks=random.Random(42).sample(range(len(rows)),100)
        batch=[]
        for i in picks:
            r=rows[i];x=r['text'].split()
            flags=[hints.get(z['code'],z['code']) for z in audit[i]['issues']]
            if n=='m3' and re.search(r'Ảnh|:|[0-9]|\(|phóng viên|cho biết|nói|tài khoản',r['text']):flags.append('Xem địa danh, thông tin nguồn và độ tự nhiên sau khi thay tên đường')
            if n=='m2_short' and re.search('hôm qua|đã|sau|vượt|giao thông|tối qua|ghi nhận',r['text'],re.I):flags.append('Kiểm tra mốc thời gian và tính hợp lý sau đổi nhãn')
            if n=='m5' and len(r['labels'])>1:flags.append('Kiểm tra hai địa điểm có sắc thái khác nhau')
            if n=='m4' and any(phrase(x,o)=='chống ngập' for a,o,p in r['labels']):flags.append('Phân biệt hành động đã thực hiện với kế hoạch')
            pairs=[f'{phrase(x,a)} → {phrase(x,o)} · {p}' for a,o,p in r['labels']]
            advice='Đề xuất loại nếu không xác nhận được địa danh' if n=='m3' and re.search('giao lộ|đoạn qua|địa bàn',r['text'],re.I) else 'Nghiêng về đạt, cần đọc lại'
            batch.append(dict(advice=advice,id=n+'-'+str(i+1),text=r['text'],pairs=pairs or ['Không có bộ ba'],flag=' · '.join(dict.fromkeys(flags)),reason=tips[n],orig=' '.join(t[r['source']]) if n in ('m2_short','m3') else ''))
        samples[n]=sorted(batch,key=lambda x:bool(x['flag']),reverse=True)
        print(n,sum(bool(b['flag']) for b in batch))
    version=hashlib.sha256((json.dumps(samples,sort_keys=True)+''.join(digest(work/(n+'.json')) for n in names)).encode()).hexdigest()[:16]
    dump(work/'review_key.json',dict(version=version,ids={n:[r['id'] for r in rows] for n,rows in samples.items()},hashes={n:digest(work/(n+'.json')) for n in names}))
    html=(src/'phase_b_review.html').read_text('utf8').replace('__KEY__',version).replace('__DATA__',json.dumps(samples,ensure_ascii=False).replace('<','\\u003c'))
    (work/'Thuan_duyet_500.html').write_text(html,'utf8')
def score(path):
    key=load(work/'review_key.json');ans=load(path)
    if ans['version']!=key['version']:raise ValueError('Wrong review version')
    result={}
    for n,ids in key['ids'].items():
        if digest(work/(n+'.json'))!=key['hashes'][n]:raise ValueError('Changed pool')
        v=[ans['votes'].get(i,{}).get('v') for i in ids]
        if len(ids)!=100 or len(set(ids))!=100 or not set(v)<={'yes','no'}:raise ValueError('Incomplete '+n)
        result[n]=dict(reviewed=100,accepted=v.count('yes'),assisted_human_accept_pct=v.count('yes'),remove=[i for i,z in zip(ids,v) if z=='no'])
    return result
if __name__=='__main__':
    if len(sys.argv)==1:make()
    else:
        result=score(Path(sys.argv[1]))
        with (work/'human_decisions.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
