"""Step 2.3. Run from repo root with python -B -m scripts.eval.phase_b_step23.
No training. Only use the two M6 choices locked in step 2.2.
"""
from pathlib import Path
import csv, json, hashlib, subprocess, sys, tempfile, os
from collections import Counter
from scripts.eval import error_analysis_aste as ea

root=Path('results/v2_experiments/phase_b')
out=root/'step23_thuan'
out.mkdir(exist_ok=True)
gold=Path('data/processed/aste_frozen_v2_real_only/test_triplets.txt')
load=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
models={'phobert_base_v2':'PhoBERT','bartpho_syllable':'BARTpho'}
names=['E1','E2','E3','E4','E5','E6']
def save_csv(name,header,rows):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

def check():
    closure=load(root/'closure_step22_406668a.json')
    official=load(root/'verified_hung_406668a.json')
    x,g=ea.load_semeval_file(gold)
    assert len(x)==688 and sum(map(len,g))==959
    result={'gold':sha(gold),'models':{}}
    errors=[];slices=[];byline=[];matrix=[];cases=[]
    for model,short in models.items():
        mix=closure['selection'][model]
        assert mix==official['selection'][model]
        key=model+'_'+mix
        paths=[root.parent/'main_table'/(model+'_real_only_test_pred.txt'),root/'benchmark_m6'/(key+'_test_pred.txt')]
        target=out/(model+'.json')
        creating=not target.exists()
        if creating:
            subprocess.run([sys.executable,'-B','-m','scripts.eval.error_analysis_aste','--gold',str(gold),'--pred',str(paths[1]),'--compare',str(paths[0]),'--out',str(target),'--markdown-out',str(out/(model+'.md')),'--seed','42','--n-bootstrap','10000'],check=True,stdout=subprocess.DEVNULL)
        d=load(target)
        if creating:
            for field,path in zip(('gold_file','pred_file','compare_file'),[gold,paths[1],paths[0]]):
                d[field]=path.as_posix()
            target.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        assert [Path(d[field]).as_posix() for field in ('gold_file','pred_file','compare_file')]==[q.as_posix() for q in (gold,paths[1],paths[0])]
        assert d['paired_bootstrap_vs_compare']==official['runs'][key]['paired_vs_real_only']
        rr=[d['reference_analysis'],d]
        pair=[ea.aligned_predictions(p,x) for p in paths]
        transition=Counter()
        for gs,a,c in zip(g,*pair,strict=True):
            for lab in gs:transition[('1' if lab in a else '0')+('1' if lab in c else '0')]+=1
        assert sum(transition.values())==959
        obj=result['models'][short]=dict(selection=mix,correct_M0_M6=dict(transition),checks={})
        for stage,r,pred,path,k in zip(['M0','M6'],rr,pair,paths,[model+'_real_only',key],strict=True):
            for code,examples in r['qualitative_case_studies_top12'].items():
                for eg in examples:
                    cases.append([short,stage,code,eg['line_idx']+1,eg['gold'] or '[]',eg['pred'] or '[]',eg['subtype']])
            tax=r['error_taxonomy_e1_e6']; buckets=tax['buckets']
            t=r['overall']['triplet_strict']
            rows=closure['runs'][k]['test']
            assert [t[i] for i in ['gold','pred','tp','f1']]==[rows[i] for i in ['Gold','Predicted','Correct','F1']]
            c=Counter();pol=Counter();tp=0;ok=0;no_pred=0;false_empty=0
            for i,(txt,gs,ps) in enumerate(zip(x,g,pred,strict=True)):
                a,z=set(gs),set(ps)
                ev,pp=ea.classify_sentence_errors(i,txt,gs,ps)
                pol.update(pp);tp+=len(a&z);ok+=a==z
                no_pred+=bool(a and not z);false_empty+=bool(z and not a)
                hits=Counter(h['bucket'] for h in ev)
                for side,miss in [('fn_count',a-z),('fp_count',z-a)]:
                    assert sum(h[side] for h in ev)==len(miss)
                for h in ev:
                    c[h['bucket']]+=1
                    for s in ['fp_count','fn_count']:c[h['bucket'],s]+=h[s]
                byline.append([short,stage,i+1,len(a),len(z),len(a&z),len(a-z),len(z-a),*[hits[k] for k in names]])
            assert tp==t['tp'] and sum(c[n] for n in names)==tax['total_error_events']
            assert tax['total_fn']==959-tp and tax['total_fp']==t['pred']-tp
            for n in names:
                row=buckets[n]
                assert (c[n],c[n,'fn_count'],c[n,'fp_count'])==(row['error_events'],row['fn_count'],row['fp_count'])
                errors.append([short,stage,n,c[n],row['share_pct'],row['fn_count'],row['fp_count']])
            assert sum(pol.values())==tp+c['E2']+c['E5']
            assert sum(v for (a,z),v in pol.items() if a!=z)==c['E5']
            for a,line in r['polarity_confusion_matrix_3x3'].items():
                for z,num in line.items():
                    assert num==pol[a,z]
                    matrix.append([short,stage,a,z,num])
            for typ,group in {'comma':r['comma_analysis']['by_sentence'],**r['provenance_slices']}.items():
                assert sum(v['n_sentences'] for v in group.values())==688
                for field in ['gold','pred','tp']:assert sum(v['triplet_strict'][field] for v in group.values())==t[field]
                for tag,v in group.items():
                    slices.append([short,stage,typ,tag,v['n_sentences'],v['triplet_strict']['f1'],v['triplet_iou50']['f1'],*[v['per_polarity'][p]['strict']['f1'] for p in ['NEG','NEU','POS']]])
            for field in ['gold','pred','tp']:
                assert sum(v['strict'][field] for v in r['opinion_length_curve'].values())==t[field]
                assert sum(v[field] for v in r['comma_analysis']['by_opinion_span'].values())==t[field]
            obj['checks'][stage]=dict(hash=sha(path),exact_sentences=ok,missed_sentences=no_pred,spurious_sentences=false_empty,matrix_total=sum(pol.values()),events=tax['total_error_events'])
        assert transition['11']+transition['10']==rr[0]['overall']['triplet_strict']['tp']
        assert transition['11']+transition['01']==rr[1]['overall']['triplet_strict']['tp']
        alt='m4' if model=='phobert_base_v2' else 'm5'
        alt_path=root/'benchmark_m1_m5'/(model+'_'+alt+'_test_pred.txt')
        alt_preds=ea.aligned_predictions(alt_path,x)
        alt_scores=ea.summarize_stats(ea.compute_sentence_stats(g,alt_preds))['triplet_strict']
        assert alt_scores['f1']==closure['runs'][model+'_'+alt]['test']['F1']
        obj['descriptive_only']=dict(method=alt,hash=sha(alt_path),scores=alt_scores)
    save_csv('bang8c.csv',['model','stage','code','test_line_1based','gold','prediction','subtype'],cases)
    save_csv('bang7.csv',['model','stage','error','events','share_pct','FN','FP'],errors)
    save_csv('bang8a.csv',['model','stage','group','slice','sentences','strict_f1','iou50_f1','NEG_f1','NEU_f1','POS_f1'],slices)
    save_csv('bang8b.csv',['model','stage','gold','prediction','count'],matrix)
    save_csv('kiem_tra_tung_cau.csv',['model','stage','test_line_1based','gold','pred','correct','FN','FP',*names],byline)
    (out/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
    return result

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    print(check())
