"""Prepare the reviewed M6 inputs once. Rebuild training files offline from the portable release."""
from scripts.dataset.phase_b_pack import *
import tempfile
release=work/'m6_release_v1'

def prepare(folder):
    from scripts.dataset.phase_b_m6_view import verify,sample_review,dest
    R,S,D,H=verify()
    lot=load(dest/'lot_decision.json')
    assert lot['decision']=='approve_lot' and lot['review']==H and lot['rows']==S['rows_sha256']
    answer=work/'thu_nhan_json/Thuan_M6_100.json'
    def unique(items):
        if len(dict(items))!=len(items):raise ValueError('Duplicate key in vote file')
        return dict(items)
    ans=json.loads(answer.read_bytes(),object_pairs_hook=unique)
    assert ans['protocol']=='m6_sample_v1'
    score=sample_review(R,S,H,ans)
    votes=ans['votes']
    by={r['id']:r for r in R}
    rejected={k for k in votes if votes[k]=='no'}
    assert rejected==set(score['check_before_release'])=={'M4-1223','M5-0352'}
    def signature(r):return (r['method'],[(len(o),p) for a,o,p in r['labels']])
    swaps={}
    for k in sorted(rejected):
        swaps[k]=next(r['id'] for r in R if not r['configs'] and not r['reason'] and r['id'] not in votes
                      and r['id'] not in swaps.values() and signature(r)==signature(by[k]))
    ids={n:[swaps.get(k,k) for k in c['ids']] for n,c in S['configs'].items()}
    selected=set().union(*ids.values())
    assert len(selected)==7338 and not selected.intersection(rejected)
    rows={k:{a:v for a,v in by[k].items() if a not in ('configs','reason')} for k in sorted(selected)}
    assert not any(by[k]['reason'] for k in selected)
    dump(folder/'augmentation.json',rows)
    report=dict(sha256_review=H,sha256_votes=digest(answer),sha256_rows=digest(folder/'augmentation.json'),
                score=score,swaps=swaps,by_method={m:dict(Counter(v for k,v in votes.items() if by[k]['method']==m)) for m in ['m3','m4','m5']},
                configs={n:dict(ids=keys,ks=S['configs'][n]['status']['ks'],counts=S['configs'][n]['counts'],
                    original_train_sha256=S['configs'][n]['check']['files_sha256']['train_triplets.txt']) for n,keys in ids.items()})
    print(score,swaps,report['by_method'],flush=True)
    dump(folder/'manifest.json',report)

def build(folder,first=False):
    report=load(folder/'manifest.json')
    rows=load(folder/'augmentation.json')
    assert digest(folder/'augmentation.json')==report['sha256_rows']
    assert len(rows)==len(set(norm(r['text']) for r in rows.values()))==7338
    assert not set(report['swaps']).intersection(rows)
    assert set(report['configs'])=={f'm6_top{k}_{n}' for k in [2,3] for n in [30,50,100]}
    assert set(rows)==set().union(*(c['ids'] for c in report['configs'].values()))
    for name,c in report['configs'].items():
        sample=[rows[k] for k in c['ids']]
        assert Counter(r['method'] for r in sample)==c['counts']
        assert len(sample)==round(5504*int(name.split('_')[-1])/100)
        meta=package(name,sample,folder)
        d=folder/meta['dataset_label']
        assert meta['ks']==c['ks']<.25 and meta['audit']['errors']==0
        assert (meta['files_sha256']['train_triplets.txt']==c['original_train_sha256'])==(not name.endswith('_100'))
        meta['status']='READY_FOR_TRAINING'
        dump(d/'split_metadata.json',meta)
        prov=d/'provenance_metadata.jsonl'
        lines=prov.read_text('utf8').splitlines()
        train_ids=load(m0/'split_ids.json')['splits']['train']
        base_lines=(m0/"provenance_metadata.jsonl").read_text("utf8").splitlines()
        assert lines[:len(base_lines)]==base_lines and len(lines)==len(base_lines)+len(sample)
        for j,r in enumerate(sample,len(base_lines)):
            entry=json.loads(lines[j])
            assert entry["line_idx"]==5504+j-len(base_lines)
            entry.update(augmentation_id=r['id'],method=r['method'])
            if 'second' in r:entry['second_parent_id']=train_ids[r['second']]
            lines[j]=json.dumps(entry,ensure_ascii=False)
        prov.write_bytes(('\n'.join(lines)+'\n').encode())
        tokens,labels=load_semeval_file(d/'train_triplets.txt')
        for x,l,r in zip(tokens[5504:],labels[5504:],sample,strict=True):
            assert x==r['text'].split() and [(list(a),list(o),p) for a,o,p in l]==[(a,o,p) for a,o,p in r['labels']]
        hashes=meta['files_sha256']
        if first:c.update(files=hashes,index_errors=0)
        else:assert hashes==c['files']
    if first:dump(folder/'manifest.json',report)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    first=sys.argv[1:]==['--prepare']
    if not first and sys.argv[1:]:raise ValueError('Expected --prepare or no arguments')
    if first and release.exists():raise FileExistsError(release)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        root=Path(tmp)
        if first:prepare(root)
        else:
            for f in ['manifest.json','augmentation.json']:shutil.copyfile(release/f,root/f)
        build(root,first)
        if first:root.rename(release)
        else:
            for d in root.glob('aste_v2_aug_*'):
                target=release/d.name
                if target.exists():
                    assert all(digest(target/p.name)==digest(p) for p in d.glob('*_triplets.txt'))
                else:d.rename(target)
    print('M6 verified')
