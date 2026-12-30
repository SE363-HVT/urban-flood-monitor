"""Independent audit of the submitted Table 5 artifacts. No training or checkpoint writes."""
import ast
import hashlib
import re
import numpy as np
from scripts.dataset.step24_trace import root, lines, read, sha, write
from scripts.eval.error_analysis_aste import compute_sentence_stats, summarize_stats
from AI.adapters.semeval_v2_loader import compute_semeval_v2_metrics, optimal_triplet_match_count

folder = root.parent / 'benchmark_h1_h6'
models = ['phobert_base_v2', 'bartpho_syllable']
pairs = ['12', '13', '45', '65', '46']
names = ['triplet_strict_f1','triplet_iou50_f1','aspect_strict_f1','opinion_strict_f1','NEG_f1','NEU_f1','POS_f1']


def parse(path):
    samples, overlaps = [], []
    for i, line in enumerate(lines(path), 1):
        sentence, raw = line.rsplit('####', 1)
        labels = []
        for a, o, pol in ast.literal_eval(raw):
            for span in (a, o):
                assert span and list(span) == list(range(span[0], span[-1]+1))
                assert 0 <= span[0] <= span[-1] < len(sentence.split())
            assert pol in ('NEG', 'NEU', 'POS')
            labels.append((tuple(a), tuple(o), pol))
            if set(a).intersection(o):
                overlaps.append(i)
        assert len(set(labels)) == len(labels)
        samples.append((sentence, labels))
    assert len(samples) == 688
    return samples, overlaps


def counts(g, p):
    def strict(x, y):
        return len(x & y), len(x)+len(y)
    a, b = set(g), set(p)
    row = [strict(a,b), (optimal_triplet_match_count(g,p,.5), len(a)+len(b))]
    for i in (0,1):
        row.append(strict({t[i] for t in a}, {t[i] for t in b}))
    for c in ('NEG','NEU','POS'):
        row.append(strict({t for t in a if t[2]==c}, {t for t in b if t[2]==c}))
    return row


def compare(data, results):
    # Multiplicities per sentence, common to both sides of every comparison.
    rng = np.random.default_rng(42)
    weights = np.array([np.bincount(r, minlength=688) for r in rng.integers(688,size=(10000,688))],float)
    weights = np.vstack((np.ones(688),weights))
    values = {}
    for k, rows in data.items():
        total = (weights @ np.array(rows).reshape(688,-1)).reshape(-1,7,2)
        values[k] = (2*total[:,:,0]/total[:,:,1])*100
    checked = {}
    for model in models:
        block = results[model]
        for j, name in enumerate(names):
            family = []
            for a,b in pairs:
                key = f'H{a}_minus_H{b}'
                item = block[key]
                assert item['n_resamples']==10000 and item['seed']==42
                assert (item['branch_a'],item['branch_b']) == ('H'+a,'H'+b)
                saved = item['metrics'][name]
                x,y = (values[model+'_h'+h][:,j] for h in (a,b))
                diff = x-y
                z = diff[1:]
                p = min(1., 2*min(np.mean(z<=0),np.mean(z>=0)))
                obs = [round(float(v),2) for v in (x[0],y[0],diff[0],*np.percentile(z,[2.5,97.5]))]
                assert obs == [saved['model_a_f1'],saved['model_b_f1'],saved['delta_f1'],*saved['delta_ci95']], (model,key,name,obs,saved)
                assert round(float(p),4)==saved['p_value_two_sided'] and (p<.05)==saved['significant_0_05'] and (p<.01)==saved['significant_0_01']
                family.append((float(p),key,saved))
            adj = 0
            for rank,(p,key,saved) in enumerate(sorted(family)):
                adj = min(1., max(adj, (5-rank)*p))
                assert round(adj,4)==saved['p_value_holm'] and (adj<.05)==saved['significant_holm_0_05']
                checked[f'{model}/{key}/{name}'] = saved
    return checked


def main():
    if not __debug__:
        raise RuntimeError('Run without -O')
    s = read(folder/'summary.json')
    info = read(root/'manifest.json')['sets']
    assert s['git_commit']=='edf056b00b67c47f6c2d706107f572cfb7616136'
    assert s['completed_runs']==s['total_runs']==len(s['table5'])==12 and not s['failed_runs']
    keys = {m+'_h'+str(i) for m in models for i in range(1,7)}
    assert set(s['runs'])==keys
    files = {k+ext for k in keys for ext in ('_metrics.json','_dev_pred.txt','_test_pred.txt')} | {'summary.json'}
    assert files == {p.name for p in folder.iterdir() if p.is_file()}
    data, evidence, weights = {}, {}, set()
    for k in sorted(keys):
        model,h = k.rsplit('_',1)
        h = h.upper()
        v = s['runs'][k]
        t, = [x for x in s['table5'] if x['branch']==h and x['model_key']==model]
        m = read(folder/(k+'_metrics.json'))
        assert v['status']=='completed' and m['model_key']==v['model_key']==model and m['branch']==v['branch']==h
        assert m['data_commit']==s['git_commit'] and m['release_id']=='h24_v1'
        assert m['seed']==m['random_seed']==v['seed']==42 and m['selection_criterion']=='dev_triplet_strict_f1'
        assert (m['max_len']==256 if model.startswith('pho') else m['target_mode']=='surface' and m['num_beams']==4)
        study = m['optuna_study']
        trials = study['all_trials']
        assert len(trials)==3 and {r['number'] for r in trials}=={1,2,3}
        assert all(np.isfinite(r['value']) and (r.get('state')=='TrialState.COMPLETE' or ('state' not in r and model.startswith('bart'))) for r in trials)
        best, = [r for r in trials if r['number']==study['best_trial_number']]
        assert best['value']==study['best_score']==max(r['value'] for r in trials)
        assert best['params']==study['best_params']==v['best_params']==m.get('ckpt_best_params',m.get('ckpt_hyperparameters'))
        assert v['best_epoch']==m['ckpt_best_epoch']>0 and m['ckpt_best_val_triplet_f1']==v['dev']['Strict_F1']
        for key in ('gpu_name','gpu_uuid','checkpoint_dir','checkpoint_weights_file','checkpoint_weights_sha256','train_time_sec','total_tune_and_train_time_sec'):
            assert m[key]==v[key], (k,key)
        assert v['total_tune_and_train_time_sec']>=v['train_time_sec']>0
        assert re.fullmatch('[0-9a-f]{64}',m['checkpoint_weights_sha256'])
        weights.add(m['checkpoint_weights_sha256'])
        assert t['train_rows']==info[h]['train']
        out = evidence[k] = {'pruned':m.get('checkpoint_weights_pruned_after_hash'), 'unaligned_test':m.get('Unaligned_Predicted_Triplets',0)}
        for split in ('train','dev','test'):
            file = split+'_triplets.txt'
            path = root/'sets'/h/file
            assert sha(path)==info[h]['files'][file]==v[split+'_sha256']==m[split+'_sha256']
            assert len(lines(path))==info[h][split]==v[split+'_rows']==m[split+'_rows_loaded']
            if split=='train':
                continue
            pred = folder/f'{k}_{split}_pred.txt'
            assert pred.as_posix()==v[split+'_pred_file']==m[split+'_predictions_file'].removeprefix('/home/counting/Workspaces/ryan/RadiNet/')
            digest = hashlib.sha256(pred.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
            assert digest==v[split+'_pred_sha256']
            gold,_ = parse(path)
            predicted, overlaps = parse(pred)
            assert [x for x,_ in gold]==[x for x,_ in predicted]
            g,p = [y for _,y in gold],[y for _,y in predicted]
            stats = compute_semeval_v2_metrics(g,p)
            verified = m[f'verified_{split}_metrics']
            assert summarize_stats(compute_sentence_stats(g,p))==verified['full_stats']
            strict = stats['Triplet_Strict_Match']
            metrics = dict(Precision=strict['Precision'], Recall=strict['Recall'], Strict_F1=strict['F1'],
                           IoU_50_F1=stats['Triplet_IoU_50']['F1'], POS_F1=stats['Polarity_Per_Class']['POS']['F1'])
            for field,value in metrics.items():
                assert value==verified[field]==t[split+'_'+field]==v[split][field], (k,split,field,value)
            assert all(strict[x]==v[split][x] for x in ('Gold','Predicted','Correct'))
            if split=='test':
                for field,value in stats.items():
                    assert m[field]==value,(k,field,m[field],value)
                data[k] = [counts(a,b) for a,b in zip(g,p)]
                out['strict_if_unaligned_counted_as_fp'] = round(200*strict['Correct']/(strict['Gold']+strict['Predicted']+out['unaligned_test']),2)
            out[split] = dict(metrics,overlap_lines=overlaps,sha256_lf=digest)
    assert len(weights)==12
    checked = compare(data,s['paired_bootstrap_test'])
    assert len(checked)==70
    write(root/'audit_table5.json',dict(summary_sha256_lf=hashlib.sha256((folder/'summary.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest(), runs=evidence, comparisons=checked))
    print('Verified 37 files, 12 runs, 24 x 688 predictions, 120 table values, 70 bootstrap comparisons and Holm adjustments.')


if __name__ == '__main__':
    main()
