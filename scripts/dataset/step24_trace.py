"""Prove phase membership from the archived ordered master, never by text similarity."""
from pathlib import Path
import json,hashlib,collections
base=Path('data/processed/aste_frozen_v2_real_only')
root=Path('results/v2_experiments/phase_b/h24_v1')
priv=root/'private'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,d):
    text=json.dumps(d,ensure_ascii=False,indent=1)+'\n'
    if p.exists():
        if p.read_text('utf8')!=text:raise ValueError('Version exists '+str(p))
    else:p.write_bytes(text.encode())
def lines(p):return p.read_text('utf8').splitlines()
def text(s):return s.split('####')[0].strip()
def trace():
    priv.mkdir(exist_ok=True,parents=True)
    from scripts.dataset.strip_provenance_and_freeze_splits import strip_hashtags_from_line
    sources=[Path(f'data/validate_label/thuan/phase{i}.txt') for i in [1,2]]
    master=base.parent/'aste_v3_format/master_v2_10k_triplets.txt'
    a,b=map(lines,sources)
    assert (len(a),len(b))==(500,2000) and lines(master)[:2500]==a+b
    prov=base/'provenance_metadata.jsonl'
    meta=list(map(json.loads,lines(prov)))
    ids=read(base/'split_ids.json')['splits']
    files={s:base/(s+'_triplets.txt') for s in ['train','dev','test']}
    splits={s:lines(p) for s,p in files.items()}
    assert len(meta)==len({r['record_id'] for r in meta})==6880
    located=[];freq=collections.Counter()
    for r in meta:
        j=r['master_idx']; i=r['line_idx'];s=r['split']
        assert r['record_id']==ids[s][i]==f'master_{j:05d}'
        if j>=2500:continue
        cleaned=strip_hashtags_from_line((a+b)[j])[0]
        assert text(cleaned)==text(splits[s][i])
        phase=1 if j<500 else 2
        freq[s+str(phase)]+=1
        located.append(dict(id=r['record_id'],phase=phase,source_line=j+1 if phase==1 else j-499,split=s,index=i))
    assert len(located)==2500
    keep=[q['index'] for q in located if q['split']=='train']
    keep.sort()
    assert len(keep)==1960
    tr=splits['train'];human={text(tr[i]) for i in keep}
    rest=sorted(set(range(5504))-set(keep))
    overlap=[i for i in rest if text(tr[i]) in human]
    assert not human.intersection(text(l) for s in ['dev','test'] for l in splits[s])
    write(root/'lineage.json',dict(sha256={str(p.as_posix()):sha(p) for p in sources+[master,prov,*files.values()]},counts=freq,records=located,train=keep,rest=rest,distinct=len(human),rest_overlap_indices=overlap))
    write(priv/'blind.json',[dict(id=ids['train'][i],sentence=text(tr[i])) for i in keep])
    print(freq,len(human),len(overlap))
if __name__=='__main__':trace()
