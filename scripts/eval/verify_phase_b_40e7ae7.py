"""Rebuild M1-M5 inputs, validate Hưng's metadata and compare predictions with M0."""
import json
import hashlib
from pathlib import Path
from scripts.eval.audit_hung_6882634 import audit, check, work, load, DATA, MODELS
from scripts.eval.error_analysis_aste import (
    load_semeval_file, aligned_predictions, compute_sentence_stats,
    paired_bootstrap_compare, summarize_stats,
)


def measure():
    result = audit()
    bench = work / 'benchmark_m1_m5'
    meta_file = bench / 'training_metadata_m1_m5.json'
    meta = load(meta_file)
    check(meta['data_commit'] == DATA and meta['release_id'] == 'cdf75a6de13a7f86', 'release')
    check(meta['runs'].keys() == result['runs'].keys(), 'inventory')
    result['metadata_sha256_lf'] = hashlib.sha256(meta_file.read_text('utf8').encode()).hexdigest()
    baseline = {}
    test = Path('data/processed/aste_frozen_v2_real_only/test_triplets.txt')
    texts, labels = load_semeval_file(test)

    def stats(path):
        return compute_sentence_stats(labels, aligned_predictions(path, texts))

    for name in MODELS:
        prefix = work.parent / 'main_table' / (name + '_real_only')
        baseline[name] = stats(Path(str(prefix)+'_test_pred.txt'))
        saved = load(Path(str(prefix)+'_metrics.json'))
        check(summarize_stats(baseline[name])['triplet_strict']['f1'] == saved['Triplet_Strict_Match']['F1'], name)
    for key, row in result['runs'].items():
        m = meta['runs'][key]
        original = load(bench / (key + '_metrics.json'))
        name = m['model_key']
        check(key == name + '_' + m['method'] and m['model_name'] == MODELS[name], key)
        for field in ('train_sha256','dev_sha256','test_sha256','data_commit','release_id'):
            check(m['provenance'][field] == original[field], key + field)
        check(m['best_val_triplet_f1'] == row['dev']['strict']['F1'], key+' dev')
        check(m['test_strict_triplet_f1'] == row['test']['strict']['F1'], key+' test')
        check(m['random_seed'] == row['seed'] == 42, key+' seed')
        check(m['selection_criterion'] == 'validation_strict_semeval_triplet_f1', key+' selection')
        check(m['timing_sec']['train_time_sec'] == row['train_seconds'], key+' runtime')
        check(1 <= m['best_epoch'] <= m['epochs_ran'] <= m['max_epochs'] == 25, key+' epochs')
        check(m['epochs_ran'] == min(m['best_epoch'] + m['early_stopping_patience'],25), key+' patience')
        opt = m['optuna']
        check(len(opt['all_trials']) == opt['n_trials'] == 3 and opt['trial_epochs'] == 5, key+' optuna')
        trials = opt['all_trials']
        row['trial_states_as_exported'] = [t.get('state') for t in trials]
        check(all(isinstance(t['value'], (int, float)) and t['params'] for t in trials), key+' values')
        check(all(t.get('state') in (None,'TrialState.COMPLETE') for t in trials), key+' trials')
        best = max(opt['all_trials'], key=lambda t:t['value'])
        check((best['number'], best['value']) == (opt['best_trial_number'], opt['best_trial_val_f1']), key+' best trial')
        check(best['params'] == {k:v for k,v in m['hyperparameters'].items() if v is not None}, key+' params')
        row['best_epoch'] = m['best_epoch']
        row['epochs_ran'] = m['epochs_ran']
        row['hyperparameters'] = m['hyperparameters']
        row['missing_in_original_metrics'] = row.pop('missing')
        paired = paired_bootstrap_compare(stats(bench/(key+'_test_pred.txt')), baseline[name], 10000, 42)
        row['paired_vs_real_only'] = paired
        check(paired['metrics']['triplet_strict_f1']['model_a_f1'] == row['test']['strict']['F1'],key+' F1')
        check(paired['metrics']['POS_f1']['model_a_f1'] == row['test']['polarities']['POS']['F1'],key+' POS')
    # Separate exploratory families for strict and POS across the ten runs.
    for metric in ['triplet_strict_f1','POS_f1']:
        scores = [r['paired_vs_real_only']['metrics'][metric] for r in result['runs'].values()]
        adjusted = 0
        for i,score in enumerate(sorted(scores,key=lambda x:x['p_value_two_sided'])):
            adjusted = min(1,max(adjusted,(len(scores)-i)*score['p_value_two_sided']))
            score['holm_within_metric'] = round(adjusted,4)
    return result


if __name__ == '__main__':
    report = measure()
    with (work/'verified_m1_m5_40e7ae7.json').open('x',encoding='utf8') as stream:
        json.dump(report,stream,ensure_ascii=False,indent=2)
