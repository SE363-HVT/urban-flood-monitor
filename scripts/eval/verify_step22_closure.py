"""Local sign-off for Step 2.2. Requires the original review forms. No GPU or English data."""
from pathlib import Path
import hashlib,json,re,tempfile
from scripts.dataset.phase_b_human import materialize
from scripts.dataset.phase_b_pack import ks
from scripts.eval.error_analysis_aste import load_semeval_file,aligned_predictions

b=Path('results/v2_experiments/phase_b')
doc=Path('documents/dataset_pipeline_v2')
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def score(gold,pred,pol=None):
    ng=np=tp=0
    for g,p in zip(gold,pred,strict=True):
        a={x for x in g if pol is None or x[2]==pol}
        z={x for x in p if pol is None or x[2]==pol}
        ng+=len(a);np+=len(z);tp+=len(a&z)
    return dict(Precision=round(100*tp/np,2),Recall=round(100*tp/ng,2),
                F1=round(200*tp/(ng+np),2),Correct=tp,Gold=ng,Predicted=np)

def audit(tmp):
    if not __debug__:raise RuntimeError('Requires assertions')
    saved=read(b/'verified_hung_406668a.json')
    m6=b/'m6_release_v1'
    release=b/'release_v1'
    info=read(release/'manifest.json')['methods']
    final=read(m6/'manifest.json')
    votes=read(b/'thu_nhan_json/completed.json')['votes']
    assert len(votes)==500
    form=b/'thu_nhan_json/Thuan_M6_100.json'
    v=read(form)['votes']
    assert sha(form)==final['sha256_votes'] and set(v)==set(read(b/'m6_review_v1/review.json')['audit']) and len(v)==100
    assert sum(x=='yes' for x in v.values())==final['score']['accepted']==98
    assert {k for k,x in v.items() if x=='no'}==set(final['swaps'])
    aug=read(m6/'augmentation.json')
    assert len(aug)==7338 and not set(final['swaps']).intersection(aug)
    assert set(final['swaps'].values())<=aug.keys()
    assert set(aug)==set().union(*(c['ids'] for c in final['configs'].values()))
    materialize(release,tmp)
    ref=Path('data/processed/aste_frozen_v2_real_only')
    truth={s:load_semeval_file(ref/(s+'_triplets.txt')) for s in ['dev','test']}
    training=(ref/'train_triplets.txt').read_bytes()
    assert len(training.splitlines())==5504
    out=dict(accepted={'m6':98},ks={},runs={},selection={},table6={},verified_cells=0)
    dirs={'real_only':ref}
    for k,c in info.items():
        vs=[x['v'] for i,x in votes.items() if i.rsplit('-',1)[0]==k]
        assert len(vs)==c['reviewed']==100 and vs.count('yes')==c['human_accepted']
        out['accepted'][k]=vs.count('yes')
        dirs[k]=tmp/('aste_v2_aug_'+k)
        assert ks(read(release/(k+'.json')))==c['ks']<.25
        out['ks'][k]=c['ks']
    for k,c in final['configs'].items():
        dirs[k]=m6/('aste_v2_aug_'+k)
        assert len(set(c['ids']))==len(c['ids'])==round(5504*int(k.split('_')[-1])/100)
        assert ks([aug[i] for i in c['ids']])==c['ks']<.25
        out['ks'][k]=c['ks']
    for k,d in dirs.items():
        assert (d/'train_triplets.txt').read_bytes().startswith(training)
        for split in truth:assert sha(d/(split+'_triplets.txt'))==sha(ref/(split+'_triplets.txt'))
    bench=b/'benchmark_m6'
    metadata=read(bench/'training_metadata_m6.json')
    assert {p.name for p in bench.iterdir()}==set(saved['delivery']['benchmark_m6']) and len(saved['delivery']['benchmark_m6'])==37
    for model in ('phobert_base_v2','bartpho_syllable'):
        table=out['table6'][model]={}
        for k,d in dirs.items():
            six=k in final['configs']
            folder=bench if six else (b.parent/'main_table' if k=='real_only' else b/'benchmark_m1_m5')
            key=model+'_'+k
            report=read(folder/(key+'_metrics.json'))
            if k!='real_only':
                for s in ['train','dev','test']:assert report[s+'_sha256']==sha(d/(s+'_triplets.txt')),key
            row=out['runs'][key]={}
            for s,(x,g) in truth.items():
                loc=b/'dev_from_hung' if s=='dev' and folder.name=='benchmark_m1_m5' else folder
                y=aligned_predictions(loc/(key+'_'+s+'_pred.txt'),x)
                assert len(y)==688
                row[s]=score(g,y)
                row[s+'_pos']=score(g,y,'POS')
                src=report if s=='test' else metadata['runs'][key]['dev_strict_metrics'] if six else None
                if src:
                    assert row[s]==src['Triplet_Strict_Match'] and row[s+'_pos']==src['Polarity_Per_Class']['POS'],(key,s)
        def rank(k):
            r=out['runs'][model+'_'+k]
            return r['dev']['F1'],r['dev_pos']['F1']
        win=max(final['configs'],key=rank)
        assert win==metadata['dev_selection_summary'][model]['selected_config']==saved['selection'][model]
        out['selection'][model]=win
        for k in ['real_only','m1','m2_short','m3','m4','m5',win]:
            r=out['runs'][model+'_'+k]
            table[k]=dict(dev=r['dev']['F1'],test=r['test'],pos=r['test_pos'])
    assert out['table6']==saved['table6']
    expected=[]
    for name,table in out['table6'].items():
        for i,r in enumerate(table.values()):
            expected.append(('PhoBERT' if name.startswith('pho') else 'BARTpho','M'+str(i),
                             [r['dev'],*[r['test'][k] for k in ['Precision','Recall','F1']],r['pos']['F1']]))
    for p in [doc/'NHAT_KY_BAN_GIAO_RADINET.md',next(doc.glob('KE_HOACH*8_10*')),next(doc.glob('HUONG_DAN_LO*')),b/'SO_LIEU_PAPER_B1_B2.md']:
        lines=p.read_text('utf8').split('#### Bảng 6 · So sánh phương pháp tăng cường dữ liệu tiếng Việt')[-1].splitlines()
        rows=[l for l in lines if re.match(r'^\| (PhoBERT|BARTpho) \| M[0-6]',l)][:14]
        for l,(name,k,values) in zip(rows,expected,strict=True):
            fields=[s.strip() for s in l.strip('|').split('|')]
            assert fields[0]==name and fields[1].split()[0]==k and [float(x.replace(',','.')) for x in fields[2:]]==values,(p,l)
            out['verified_cells']+=len(values)
    assert out['verified_cells']==280 and len(out['runs'])==24
    assert all(sha(Path(p))==h for p,h in read(b/'SHA256.json').items())
    return out

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        data=audit(Path(tmp)/'restored')
    path=b/'closure_step22_406668a.json'
    if path.exists():assert data==read(path)
    else:
        with path.open('x',encoding='utf8') as f:json.dump(data,f,indent=2)
    print(data['selection'],data['accepted'],data['verified_cells'])
