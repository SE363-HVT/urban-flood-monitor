"""Read private votes, keep the sample denominator fixed, export only additions and aggregates."""
from pathlib import Path
import argparse, json, hashlib, tempfile
from scripts.dataset.phase_b_review import score
from scripts.dataset.phase_b_pack import work,names,load,dump,package,ks,m0,rowtext
from scripts.dataset.phase_b_pilot import pilot

def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError('Duplicate JSON key: '+k)
        result[k]=v
    return result

def combine(path):
    key=load(work/'review_key.json')
    ans=json.loads(path.read_bytes(),object_pairs_hook=unique)
    if ans.get('version')!=key['version']:raise ValueError('Wrong review version')
    expected={i for group in key['ids'].values() for i in group}
    votes=ans['votes']
    if set(votes)!=expected or len(expected)!=500:
        raise ValueError(f'Expected 500 unique IDs, missing {len(expected-set(votes))}, extra {len(set(votes)-expected)}')
    human=score(path)
    _,qa=pilot()
    if qa!=load(work/'gpu_pilot/qa.json')['methods']:raise ValueError('QA changed')
    summary={};pools={}
    for name in names:
        sample=set(key['ids'][name])
        no=set(human[name]['remove'])
        blocked=set(qa[name]['excluded'])
        both=no & blocked
        pool=load(work/(name+'.json'))
        rows=[r for i,r in enumerate(pool,1) if f'{name}-{i}' not in blocked|no]
        summary[name]=dict(reviewed=100,human_accepted=100-len(no),
            assisted_human_accept_pct=100-len(no),auto_pass_in_sample=100-len(sample&blocked),
            both_pass=100-len(sample&(no|blocked)),human_only_excluded=len(no-blocked),
            auto_only_excluded_in_sample=len((sample&blocked)-no),both_excluded=len(both),
            initial_pool=len(pool),retained=len(rows),ks=ks(rows) if any(r['labels'] for r in rows) else None)
        pools[name]=rows
    return summary,pools,ans.get('protocolApproved') is True

def fingerprint(path):
    return hashlib.sha256(path.read_text(encoding='utf-8-sig').encode()).hexdigest()

def prepare(path,output):
    summary,pools,approved=combine(path)
    if not approved:raise ValueError('Votes scored, but protocol not confirmed')
    if output.exists():raise FileExistsError(output)
    with tempfile.TemporaryDirectory(dir=output.parent) as td:
        tmp=Path(td);public=tmp/'public';public.mkdir()
        for name,rows in pools.items():
            if not rows or summary[name]['ks'] is None or summary[name]['ks']>=.25:
                raise ValueError(f'KS or empty pool: {name}')
            meta=package(name,rows,tmp/'audit')
            if meta['audit']['errors']:raise ValueError('Index errors')
            dump(public/(name+'.json'),rows)
        dump(public/'manifest.json',dict(review_version=load(work/'review_key.json')['version'],
             method='One reviewer with suggestions. Automatic QA applied separately.',methods=summary,
             inputs={p.name:fingerprint(p) for p in m0.glob('*_triplets.txt')},
             additions={p.name:fingerprint(p) for p in public.glob('*.json')}))
        public.rename(output)

def materialize(public,output):
    if output.exists():raise FileExistsError(output)
    manifest=load(public/'manifest.json')
    if manifest['review_version']!=load(work/'review_key.json')['version']:raise ValueError('Wrong version')
    if not __debug__:
        raise ValueError('Run without -O so all index checks are enabled')
    inputs={p.name:fingerprint(p) for p in m0.glob('*_triplets.txt')}
    if set(inputs)!={'train_triplets.txt','dev_triplets.txt','test_triplets.txt'} or inputs!=manifest['inputs']:
        raise ValueError('Wrong M0')
    if set(manifest['methods'])!=set(names) or set(manifest['additions'])!={n+'.json' for n in names}:
        raise ValueError('Unexpected release inventory')
    with tempfile.TemporaryDirectory(dir=output.parent) as td:
        root=Path(td)/'splits'
        for name in names:
            src=public/(name+'.json')
            if fingerprint(src)!=manifest['additions'][src.name]:raise ValueError('Changed additions')
            rows=load(src)
            if len(rows)!=manifest['methods'][name]['retained']:raise ValueError('Count mismatch')
            meta=package(name,rows,root)
            if abs(meta['ks']-manifest['methods'][name]['ks'])>1e-10:
                raise ValueError('KS mismatch')
            meta['status']='ASSISTED_REVIEW_AND_QA'
            dump(root/('aste_v2_aug_'+name)/'split_metadata.json',meta)
        root.rename(output)

def dev_trials(public,dev,output):
    # Only operate on released pools. Never fall back to the pre-review pilot.
    from scripts.dataset.phase_b_release import rank,mixes
    if output.exists():raise FileExistsError(output)
    with tempfile.TemporaryDirectory(dir=output.parent) as td:
        root=Path(td)/'trials'
        materialize(public,Path(td)/'check')
        pools={name:load(public/(name+'.json')) for name in names}
        order,scores=rank(pools,dev,['phobert_base_v2','bartpho_syllable'])
        root.mkdir()
        trials={}
        for name,status,rows in mixes(pools,order):
            trials[name]=status
            if 'blocked' not in status:
                package(name,rows,root)
                dump(root/(name+'.json'),rows)
        dump(root/'selection.json',dict(order=order,scores=scores,trials=trials,
            release=fingerprint(public/'manifest.json')))
        root.rename(output)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--answer',type=Path)
    parser.add_argument('--release',type=Path)
    parser.add_argument('--restore',type=Path)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--dev-dir',type=Path)
    args=parser.parse_args()
    if args.dev_dir and not args.restore:parser.error('Need reviewed release --restore')
    if args.restore:
        if not args.output:parser.error('Need output')
        if args.dev_dir:dev_trials(args.restore,args.dev_dir,args.output)
        else:materialize(args.restore,args.output)
    else:
        choices=[args.answer] if args.answer else list((work/'thu_nhan_json').glob('*.json'))
        if len(choices)!=1:parser.error('Need exactly one answer file or --answer')
        print(json.dumps(combine(choices[0])[0],indent=2))
        if args.release:prepare(choices[0],args.release)
