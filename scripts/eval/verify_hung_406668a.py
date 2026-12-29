"""Verify M6 and SemEval from the repository root, without loading checkpoints."""
import ast, json, hashlib, subprocess, sys
from pathlib import Path
from AI.adapters.semeval_v2_loader import compute_semeval_v2_metrics, load_semeval_v2_items
from scripts.eval.error_analysis_aste import load_semeval_file, aligned_predictions, compute_sentence_stats, paired_bootstrap_compare

b=Path('results/v2_experiments/phase_b')
load=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def check(ok,*args):
    if not ok:raise ValueError(args)
def points(folder,key,split,goldfile,seen):
    x,g=load_semeval_file(goldfile)
    path=folder/f'{key}_{split}_pred.txt'
    y=aligned_predictions(path,x)
    check(len(path.read_text('utf8').splitlines())==len(x),key,split)
    h=sha(path)
    check(h not in seen and h!=sha(goldfile),key,split,'duplicate')
    seen.add(h)
    sc=compute_semeval_v2_metrics(g,y)
    for pol in ['NEG','NEU','POS',None]:
        def subset(l):return {z for z in l if not pol or z[2]==pol}
        pairs=[(subset(a),subset(c)) for a,c in zip(g,y,strict=True)]
        tp=sum(len(a&c) for a,c in pairs)
        ng=sum(len(a) for a,c in pairs)
        np=sum(len(c) for a,c in pairs)
        row=sc['Polarity_Per_Class'][pol] if pol else sc['Triplet_Strict_Match']
        check([row[k] for k in ('Gold','Predicted','Correct','F1')]==[ng,np,tp,round(200*tp/(ng+np),2)],key,pol)
    return sc,compute_sentence_stats(g,y)

def verify():
    root=b/'m6_release_v1'
    cfg=load(root/'manifest.json')['configs']
    out={'runs':{},'delivery':{},'source_duplicates':{},'selection':{},'table6':{}}
    seen=set()
    arrays={}
    for vi,folder,models,methods,base,commit in [
        (True,b/'benchmark_m6',['phobert_base_v2','bartpho_syllable'],list(cfg),'9895918','dbc4062'),
        (False,b/'sanity_check_semeval',['xlm_roberta_base','mt5_base'],['14res','16res'],'dbc4062','406668a')]:
        meta=next(folder.glob('training_metadata*.json'))
        d=load(meta)
        keys={f'{model}_{method}' for model in models for method in methods}
        files={meta}|{folder/(k+t) for k in keys for t in ['_metrics.json','_dev_pred.txt','_test_pred.txt']}
        check(keys==set(d['runs']) and files==set(folder.iterdir()),folder,'inventory')
        out['delivery'][folder.name]={}
        for path in sorted(files):
            payload=subprocess.check_output(['git','show',commit+':'+path.as_posix()])
            check(payload.decode().replace('\r\n','\n')==path.read_text('utf8'),path)
            out['delivery'][folder.name][path.name]=hashlib.sha256(payload).hexdigest()
        for method in methods:
            data=root/('aste_v2_aug_'+method) if vi else Path('data/external/semeval_aste_v2')/method
            sizes=[5504+len(cfg[method]['ids']),688,688] if vi else ([1266,310,492] if method=='14res' else [857,210,326])
            splits={k:data/(k+'_triplets.txt') for k in ('train','dev','test')}
            for (k,p),n in zip(splits.items(),sizes,strict=True):
                check(len(p.read_text('utf8').splitlines())==n,p)
                if vi:check(sha(p)==cfg[method]['files'][p.name],p)
            if not vi:
                items=load_semeval_v2_items(str(splits['train']))
                check(len(items)==sizes[0],method)
                dup=[]
                for j,line in enumerate(splits['train'].read_text('utf8').splitlines(),1):
                    raw=ast.literal_eval(line.split('####')[1])
                    unique=set(map(str,raw))
                    if len(raw)!=len(unique):dup.append(j)
                    check(len(items[j-1]['semeval_triplets'])==len(unique),method,j)
                out['source_duplicates'][method]=dup
            for model in models:
                key=model+'_'+method
                r=d['runs'][key];q=load(folder/(key+'_metrics.json'));p=r['provenance']
                check(q['model_key']==r['model_key']==model and q['data_commit']==p['data_commit'] and q['data_commit'].startswith(base),key,'identity')
                check(r['random_seed']==q['random_seed']==q['seed']==42 and r['format']==q['format']=='semeval_v2',key,'seed')
                check(1<=r['best_epoch']<=r['epochs_ran']==min(r['best_epoch']+5,25) and r['max_epochs']==25 and r['early_stopping_patience']==5,key,'epochs')
                check(r['selection_criterion']=='validation_strict_semeval_triplet_f1',key,'criterion')
                check(q.get('max_len')==256 if model.startswith(('xlm','pho')) else (q['target_mode'],q['num_beams'],q['surface_delimiter'])==('surface',4,'|'),key,'decoding')
                if vi:check(q['method']==r['method']==method and r['train_sentences']==sizes[0] and p['release_id']==q['release_id']=='m6_release_v1',key)
                else:check([r['dataset_counts'][k] for k in splits]==sizes,key)
                opt=r['optuna'];trials=opt['all_trials'];best=max(trials,key=lambda a:a['value'])
                check(len(trials)==opt['n_trials']==3 and opt['trial_epochs']==5 and len({t['number'] for t in trials})==3,key,'optuna')
                check((best['number'],best['value'])==(opt['best_trial_number'],opt['best_trial_val_f1']) and best['params']=={k:v for k,v in r['hyperparameters'].items() if v is not None},key,'params')
                res=out['runs'][key]=dict(best_epoch=r['best_epoch'],epochs=r['epochs_ran'],unaligned_test=q.get('Unaligned_Predicted_Triplets'))
                for split,path in splits.items():
                    check(sha(path)==q[split+'_sha256']==p[split+'_sha256'],key,split,'hash')
                    if split=='train':continue
                    sc,arr=points(folder,key,split,path,seen)
                    check(Path(p[split+'_pred_file'])==folder/(key+'_'+split+'_pred.txt'),key,'path')
                    for metric in ['Triplet_Strict_Match','Polarity_Per_Class']:
                        check(sc[metric]==r[split+'_strict_metrics'][metric],key,split,metric)
                    check(sc['Triplet_Strict_Match']['F1']==r['best_val_triplet_f1' if split=='dev' else 'test_strict_triplet_f1'],key,split,'F1')
                    if split=='test':
                        mismatches=[k for k,v in sc.items() if q.get(k)!=v]
                        check(not mismatches,key,mismatches)
                        arrays[key]=arr
                    res[split]=sc
        if vi:
            for model in models:
                def rank(method):
                    s=out['runs'][model+'_'+method]['dev']
                    return s['Triplet_Strict_Match']['F1'],s['Polarity_Per_Class']['POS']['F1']
                k=max(methods,key=rank);a=d['dev_selection_summary'][model]
                check(k==a['selected_config'] and rank(k)==(a['selected_dev_strict_f1'],a['selected_dev_pos_f1']),model,'dev')
                out['selection'][model]=k
    return out,arrays


def table6(out,arrays):
    data=Path('data/processed/aste_frozen_v2_real_only')
    for model,method in out['selection'].items():
        rows=out['table6'][model]={}
        for k in ['real_only','m1','m2_short','m3','m4','m5',method]:
            key=model+'_'+k
            if k==method:
                scores=out['runs'][key]
            else:
                base=k=='real_only'
                folder=b.parent/'main_table' if base else b/'benchmark_m1_m5'
                saved=load(folder/(key+'_metrics.json'))
                scores={}
                for split in ['dev','test']:
                    loc=b/'dev_from_hung' if split=='dev' and not base else folder
                    scores[split],arr=points(loc,key,split,data/(split+'_triplets.txt'),set())
                    if split=='test':
                        check(all(saved.get(q)==v for q,v in scores[split].items()),key,'reference')
                        if base:ref=arr
            rows[k]=dict(dev=scores['dev']['Triplet_Strict_Match']['F1'],test=scores['test']['Triplet_Strict_Match'],
                         pos=scores['test']['Polarity_Per_Class']['POS'])
        paired=paired_bootstrap_compare(arrays[key],ref,10000,42)
        out['runs'][key]['paired_vs_real_only']=paired
        print(key,paired['metrics']['triplet_strict_f1'],paired['metrics']['POS_f1'])
    return out

def fetch_gold():
    from urllib.request import urlopen
    for ds in ('14res','16res'):
        expected=load(b/'sanity_check_semeval'/f'mt5_base_{ds}_metrics.json')
        for split in ('train','dev','test'):
            path=Path('data/external/semeval_aste_v2')/ds/(split+'_triplets.txt')
            if path.exists():
                check(sha(path)==expected[split+'_sha256'],path)
                continue
            url='https://raw.githubusercontent.com/xuuuluuu/SemEval-Triplet-data/master/ASTE-Data-V2-EMNLP2020/'+ds+'/'+path.name
            with urlopen(url,timeout=30) as response:payload=response.read()
            check(hashlib.sha256(payload).hexdigest()==expected[split+'_sha256'],path)
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as fp:fp.write(payload)

if __name__=='__main__':
    if '--fetch-gold' in sys.argv:fetch_gold()
    out=table6(*verify())
    print('Files',sum(map(len,out['delivery'].values())), 'prediction rows',
          sum(len(p.read_text('utf8').splitlines()) for f in out['delivery'] for p in (b/f).glob('*_pred.txt')))
    saved=b/'verified_hung_406668a.json'
    if saved.exists():check(load(saved)==out,'Saved evidence differs')
    elif '--save' in sys.argv:
        with (b/'verified_hung_406668a.json').open('x',encoding='utf8') as fp:
            json.dump(out,fp,indent=2,ensure_ascii=False)
