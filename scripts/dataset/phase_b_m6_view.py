"""Build the local offline review, or verify a returned JSON without releasing data."""
from scripts.dataset.phase_b_m6_review import *
from scripts.dataset.phase_b_m5_check import normalized,decode

def verify():
    S=load(dest/'review.json')
    R=load(dest/'rows.json')
    D=load(dest/'diagnostic.json')
    H=digest(dest/'review.json')
    assert S['rows_sha256']==D['sha256']==digest(dest/'rows.json')
    assert all(digest(Path(p))==h for p,h in load(work/'SHA256.json').items())
    idx={r['id']:r for r in R}
    assert len(idx)==len(R)==9331 and len(S['configs'])==6
    assert S['audit']==random.Random(42).sample(list(idx),100)
    with (dest/'tat_ca_cau.csv').open(encoding='utf-8-sig',newline='') as f:
        assert [(r['ID'],r['Câu']) for r in csv.DictReader(f)]==[(r['id'],r['text']) for r in R]
    for n,c in S['configs'].items():
        rs=[idx[i] for i in c['ids']]
        assert len(rs)==len(set(c['ids']))==round(5504*c['status']['ratio'])
        assert {r['id'] for r in R if n in r['configs']}==set(c['ids'])
        assert not any(r['reason'] for r in rs)
        assert ks(rs)==c['status']['ks']<.25 and c['check']['audit']['errors']==0
        raw=(m0/'train_triplets.txt').read_bytes()+''.join(rowtext(r)+'\n' for r in rs).encode()
        assert hashlib.sha256(raw).hexdigest()==c['check']['files_sha256']['train_triplets.txt']
    cats=Counter()
    for d in D['results']:
        r=idx[d['id']]
        labs={(normalized(a),normalized(o),p) for a,o,p in [triple(r['text'].split(),l) for l in r['labels']]}
        y=decode(d['prediction'])
        assert d['match']==(labs==y)
        if d['match']:cats['match']+=1
        elif y and {(a,p) for a,o,p in labs}=={(a,p) for a,o,p in y}:cats['opinion_diff']+=1
        else:cats['other']+=1
    print(H,cats)
    return R,S,D,H
def sample_review(R,S,H,answer=None):
    by_id={r['id']:r for r in R}
    sample=[by_id[k] for k in S['audit']]
    assert len(set(S['audit']))==len(sample)==100
    if answer is not None:
        if answer.get('review')!=H or answer.get('rows')!=S['rows_sha256']:
            raise ValueError('Wrong dataset version')
        v=answer['votes']
        if set(v)!=set(S['audit']) or any(q not in ('yes','no') for q in v.values()):
            raise ValueError('Need exactly the 100 assigned votes')
        yes=sum(q=='yes' for q in v.values())
        return dict(human_accept_rate=yes/100,accepted=yes,rejected=100-yes,
                    check_before_release=[r['id'] for r in sample if r['configs'] and v[r['id']]=='no'])
    visible=[dict(id=r['id'],text=r['text'],labels=[' → '.join(triple(r['text'].split(),lab)) for lab in r['labels']]) for r in sample]
    template=Path(__file__).with_name('m6_sample.html').read_text('utf8')
    data=json.dumps([visible,H,S['rows_sha256']],ensure_ascii=False).replace('<',r'\u003c')
    Path('CHAM_100_M6.html').write_text(template.replace('__DATA__',data),'utf8')

def main():
    R,S,D,H=verify()
    if len(sys.argv)>1:
        ans=load(Path(sys.argv[1]))
        if ans.get('protocol')=='m6_sample_v1':
            print(sample_review(R,S,H,ans))
            return
        assert ans['review']==H and ans['rows']==S['rows_sha256']
        votes=ans['votes']
        assert set(votes)<={r['id'] for r in R} and all(v in ['yes','no'] for v in votes.values())
        assert ans['decision'] in ['approve','revise','']
        if ans['decision']=='approve':assert not any(r['configs'] and votes.get(r['id'])=='no' for r in R)
        print('Decision',ans['decision'],'sample HAR',sum(votes.get(i)=='yes' for i in S['audit'])/100 if set(S['audit'])<=votes.keys() else None)
        return
    sample_review(R,S,H)
    template=Path(__file__).with_name('m6_review.html').read_text('utf8')
    data=json.dumps([R,S,D,H],ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    Path('MO_DUYET_M6.html').write_text(template.replace('__DATA__',data),'utf8')
if __name__=='__main__':main()
