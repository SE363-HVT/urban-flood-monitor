from pathlib import Path
import hashlib,json,subprocess,sys
from scripts.eval.error_analysis_aste import load_semeval_file,aligned_predictions,compute_sentence_stats,summarize_stats
root=Path('results/v2_experiments')
work=root/'phase_b'
out=work/'supplement'
out.mkdir(exist_ok=True)
gold=Path('data/processed/aste_frozen_v2_real_only/test_triplets.txt')
texts,g=load_semeval_file(gold)
assert len(g)==688 and sum(map(len,g))==959
baseline={x['sha256']:x for x in json.loads((work/'step21/length.json').read_bytes())}
records=[]
for folder in ['main_table','classic_and_ensemble']:
 for p in sorted((root/folder).glob('*_test_pred.txt')):
    if folder=='classic_and_ensemble' and not p.name.endswith('_real_only_test_pred.txt'):continue
    prefix=p.name.removesuffix('_test_pred.txt')
    h=hashlib.sha256(p.read_bytes()).hexdigest()
    pred=aligned_predictions(p,texts)
    metrics=json.loads((p.parent/(prefix+'_metrics.json')).read_bytes())
    if prefix.endswith('_real_only'):
        assert h in baseline
        target=work/'step21'/(baseline[h]['model']+'.json')
    else:
        target=out/(prefix+'.json')
        subprocess.run([sys.executable,'scripts/eval/error_analysis_aste.py','--pred',str(p),'--out',str(target),'--markdown-out',str(target.with_suffix('.md'))],stdout=subprocess.DEVNULL,check=True)
    r=json.loads(target.read_bytes())
    assert r['overall']==summarize_stats(compute_sentence_stats(g,pred))
    assert r['overall']['triplet_strict']['f1']==metrics['Triplet_Strict_Match']['F1']
    records.append(dict(task='H-A1' if folder=='main_table' else 'H-A2',file=p.as_posix(),rows=len(pred),sha256=h,report=target.as_posix(),strict=r['overall']['triplet_strict']['f1']))
assert len(records)==16
(work/'source_audit.json').write_text(json.dumps(records,indent=2),'utf8')
print(len(records))