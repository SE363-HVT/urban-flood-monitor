"""H1-H6 materialization. Requires only frozen train/dev/test, lineage and exported index labels."""
from scripts.dataset.step24_trace import base,root,priv,sha,read,write,lines,text
from scripts.eval.error_analysis_aste import load_semeval_file
import hashlib,subprocess,sys,tempfile,shutil,json
from pathlib import Path
def canonical(p):return hashlib.sha256(p.read_text('utf8').encode()).hexdigest()
def require(value,msg):
    if not value:raise ValueError(msg)
def encode(s,labs):
    return text(s)+'####'+repr([(list(a),list(o),p) for a,o,p in labs])
def build(out):
    info=read(root/'lineage.json')
    ids=read(base/'split_ids.json')['splits']
    train=lines(base/'train_triplets.txt')
    labels=read(root/'index_labels.json')
    human=info['train'];rest=info['rest']
    require(len(set(human))==len(human)==1960 and len(rest)==3544 and sorted(human+rest)==list(range(5504)),'partition')
    require(set(labels)=={ids['train'][i] for i in human},'label ids')
    raw_meta=list(map(json.loads,lines(base/'provenance_metadata.jsonl')))
    meta={r['record_id']:r for r in raw_meta}
    splits={'H1':list(range(5504)),'H2':rest,'H3':list(range(5504)),'H4':human,'H5':human,'H6':human}
    out.mkdir(parents=True,exist_ok=True)
    result={}
    for key,order in splits.items():
        dst=out/key;dst.mkdir()
        rows=[];train_ids=[];prov=[];counts={'original':0,'raw':0,'verified':0}
        for j,i in enumerate(order):
            rid=ids['train'][i];train_ids.append(rid)
            source='original'
            if key=='H5':source='raw'
            if key in ('H3','H6') and rid in labels:source='verified'
            counts[source]+=1
            r=train[i] if source=='original' else encode(train[i],labels[rid][source])
            require(text(r)==text(train[i]),(key,i))
            rows.append(r)
            prov.append(dict(meta[rid],line_idx=j,original_train_idx=i,label_source=source))
        require(len(train_ids)==len(set(train_ids)) and not set(train_ids).intersection(ids['dev']+ids['test']),key)
        tr=dst/'train_triplets.txt'
        tr.write_bytes(('\n'.join(rows)+'\n').encode())
        if key=='H1':require(sha(tr)==sha(base/tr.name),'H1 frozen')
        for split in ['dev','test']:
            p=base/(split+'_triplets.txt')
            shutil.copyfile(p,dst/p.name)
            require(sha(dst/p.name)==sha(p)==info['sha256'][p.as_posix()],split)
            prov.extend(meta[rid] for rid in ids[split])
        hashes={p.name:sha(p) for p in dst.glob('*triplets.txt')}
        write(dst/'split_ids.json',dict(dataset_label=key,splits=dict(train=train_ids,dev=ids['dev'],test=ids['test']),files_sha256=hashes))
        (dst/'provenance_metadata.jsonl').write_bytes((''.join(json.dumps(q,ensure_ascii=False)+'\n' for q in prov)).encode())
        xs,ys=load_semeval_file(tr)
        require(len(xs)==len(rows) and all(set(a).isdisjoint(o) for labs in ys for a,o,p in labs),key+' spans')
        proc=subprocess.run([sys.executable,'-B','scripts/audit_index_integrity.py',str(tr),'--json'],capture_output=True)
        report=json.loads(proc.stdout)
        stats=report['summary']
        from collections import Counter
        errors=Counter(u['code'] for rec in report['records'] for u in rec['issues'] if u['level']=='ERROR')
        # H5 is the unedited model baseline. Count all guideline violations explicitly.
        allow={'PEOPLE_ASPECT','VEHICLE_ASPECT','GENERIC_ASPECT','BARE_TIDE_ASPECT','BARE_NOUN_AS_OPINION','CAUSATIVE_VERB','PUNCT_LEAKAGE','PREP_LEAKAGE'}
        require((not errors and proc.returncode==0) or (key=='H5' and proc.returncode==1 and errors and not set(errors)-allow),(key,errors))
        result[key]=dict(train=len(rows),dev=688,test=688,sources=counts,triplets=sum(map(len,ys)),empty=sum(not row for row in ys),files=hashes,index_errors=0,guideline_errors=dict(errors),audit_errors=stats['errors'],audit_review_records=stats['review_records'])
        write(dst/'split_metadata.json',result[key])
        print(key,len(rows),sum(map(len,ys)),stats['errors'],flush=True)
    def mapping(k):return dict(zip(splits[k],lines(out/k/'train_triplets.txt'),strict=True))
    require(mapping('H1')=={**mapping('H2'),**mapping('H4')},'H1 union')
    require(mapping('H3')=={**mapping('H2'),**mapping('H6')},'H3 union')
    require(len({tuple(map(text,mapping(k).values())) for k in ['H4','H5','H6']})==1,'paired pool')
    return result
def main():
    if not __debug__:raise RuntimeError('Run without -O')
    manifest=root/'manifest.json'
    prepare=sys.argv[1:]==['--prepare']
    if prepare and manifest.exists():raise FileExistsError(manifest)
    if not prepare and sys.argv[1:]:raise ValueError('Only --prepare or no parameters')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        dst=Path(tmp)/'sets'
        result=build(dst)
        identity=dict(sets=result,lineage_sha256_lf=canonical(root/'lineage.json'),labels_sha256_lf=canonical(root/'index_labels.json'))
        if prepare:write(manifest,identity)
        else:require(identity==read(manifest),'manifest differs')
        target=root/'sets'
        if target.exists():
            for p in dst.glob('*/*'):
                require(sha(p)==sha(target/p.relative_to(dst)),p.name)
        else:dst.rename(target)
    print('H1-H6 verified')
if __name__=='__main__':main()
