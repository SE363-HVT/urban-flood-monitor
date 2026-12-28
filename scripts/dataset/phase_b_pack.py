"""Build isolated candidate splits. Never write to frozen data."""
from scripts.dataset.phase_b_build import *
names=['m1','m2_short','m3','m4','m5']
def package(name,rows,out):
    assert name in names or name.startswith('m6_')
    if not rows or ks(rows)>=.25:raise ValueError('Empty or KS >= 0.25')
    texts=[norm(r['text']) for r in rows]
    assert not fixed.intersection(texts) and len(texts)==len(set(texts))
    assert not any('#' in r['text'] or any(',' in phrase(r['text'].split(),o) for _,o,_ in r['labels']) for r in rows)
    dst=out/('aste_v2_aug_'+name)
    dst.mkdir(parents=True,exist_ok=True)
    for split in ('dev','test'):
        file=split+'_triplets.txt'
        shutil.copyfile(m0/file,dst/file)
        assert digest(m0/file)==digest(dst/file)
    train_path=dst/'train_triplets.txt'
    basebytes=(m0/'train_triplets.txt').read_bytes()
    assert basebytes.endswith(b'\n')
    train_path.write_bytes(basebytes+(''.join(rowtext(r)+'\n' for r in rows)).encode())
    tokens,labels=load_semeval_file(train_path)
    assert tokens[:5504]==t and labels[:5504]==g and len(tokens)==5504+len(rows)
    for x,triples in zip(tokens[5504:],labels[5504:]):
        assert all(set(a).isdisjoint(o) for a,o,p in triples)
    prov=(m0/'provenance_metadata.jsonl').read_text('utf8').splitlines()
    ids=load(m0/'split_ids.json')['splits']
    for i,r in enumerate(rows):
        key=f'{name}_{i:05}'
        ids['train'].append(key)
        source=r['source']
        if type(source)==int:source=ids['train'][source]
        prov.append(json.dumps(dict(record_id=key,split='train',line_idx=i+5504,source_group='synthetic_'+name,platform=name,parent_id=source,has_artificial_prefix=False)))
    (dst/'provenance_metadata.jsonl').write_text('\n'.join(prov)+'\n','utf8')
    hashes={p.name:digest(p) for p in dst.glob('*_triplets.txt')}
    dump(dst/'split_ids.json',dict(dataset_label=dst.name,splits=ids,files_sha256=hashes))
    audit=subprocess.run([sys.executable,'scripts/audit_index_integrity.py',str(train_path),'--json'],capture_output=True)
    result=json.loads(audit.stdout)
    stats=result['summary']
    print(name,stats['errors'],stats['review_records'],len(rows),ks(rows),flush=True)
    if stats['errors']:
        print(str(result)[-500:])
        raise ValueError('index audit failed')
    audit.check_returncode()
    meta=dict(dataset_label=dst.name,status='REVIEW_REQUIRED',real=5504,aug=len(rows),ks=ks(rows),files_sha256=hashes,audit=stats)
    dump(dst/'split_metadata.json',meta)
    return meta
if __name__=='__main__':
    dump(work/'audit.json',{n:package(n,load(work/(n+'.json')),work/'candidates') for n in names})
