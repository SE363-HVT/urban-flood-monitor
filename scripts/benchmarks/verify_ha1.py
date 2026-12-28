"""Check a fixed dev prefix and both text APIs before enabling HA1."""
import argparse
import json
import os
from pathlib import Path

import torch
from fastapi.testclient import TestClient
from scripts.benchmarks.install_ha1 import ACTIVE, REV, verify
from scripts.eval.error_analysis_aste import load_semeval_file, aligned_predictions
from AI.adapters.semeval_v2_loader import (
    parse_semeval_v2_surface_string, align_text_triplets_to_indices,
)


def check(activate=False):
    pair = verify()
    torch.set_num_threads(4)
    from bigdata.ai_service import ai_microservice as ai
    if activate:
        for key in ('phobert', 'bartpho'):
            name = f'AI_{key.upper()}_CHECKPOINT_DIR'
            if os.getenv(name) and Path(os.environ[name]).resolve() != Path(pair[key]):
                raise ValueError(f'Conflicting {name}')
            os.environ[name] = pair[key]
    texts, _ = load_semeval_file(Path('data/processed/aste_frozen_v2_real_only/dev_triplets.txt'))
    ref = Path('results/v2_experiments/main_table')
    report = {'revision': REV, 'device': ai.DEVICE_STR, 'split': 'dev', 'n': 16}
    with TestClient(ai.app) as client:
        health = client.get('/health').json()
        report['models'] = health['models']
        report['default_revision'] = health.get('ha1_revision')
        if not activate and health.get('ha1_revision') != REV:
            raise RuntimeError('HA1 not selected by default')
        pho = ai.MODELS['phobert_fast']
        bart = ai.MODELS['bartpho_predictor']
        if not bart.surface or bart.num_beams != 4:
            raise ValueError('Wrong BARTpho decoding settings')
        for name in ('phobert_base_v2', 'bartpho_syllable'):
            gold = aligned_predictions(ref / f'{name}_allsyn_dev_pred.txt', texts)
            mismatches = []
            for i, words in enumerate(texts[:report['n']]):
                if name.startswith('phobert'):
                    pred, _ = pho.predict_indexed(words)
                else:
                    raw = bart.predictor.predict(' '.join(words), max_length=216, num_beams=4, no_repeat_ngram_size=0)['raw_output']
                    pred, _ = align_text_triplets_to_indices(words, parse_semeval_v2_surface_string(raw, '|'))
                if set(pred) != set(gold[i]):
                    mismatches.append(i)
            report[name] = mismatches
            print(name, 'different rows', mismatches, flush=True)
        for route, key in [('fast', 'triplets'), ('slow', 'aste_triplets')]:
            latencies = []
            for words in texts[:8]:
                text = ' '.join(words)
                expected = pho.predict(text) if route == 'fast' else bart.predict(text)['triplets']
                if not expected:
                    continue
                response = client.post('/api/v1/predict-' + route, json={'text': text})
                response.raise_for_status()
                result = response.json()
                if result[key] != expected:
                    raise ValueError(f'Unexpected {route} response')
                latencies.append(result['latency_ms'])
            if not latencies:
                raise ValueError(f'No positive outputs for {route}')
            report[route + '_ms'] = latencies
    print(json.dumps(report, indent=2))
    if report['phobert_base_v2'] or report['bartpho_syllable']:
        raise ValueError('Dev outputs differ from reference')
    if activate:
        temp = ACTIVE.with_suffix('.tmp')
        temp.write_text(json.dumps(report, indent=2), encoding='utf8')
        temp.replace(ACTIVE)
    return report


if __name__ == '__main__':
    args = argparse.ArgumentParser()
    args.add_argument('--activate', action='store_true')
    args.add_argument('--output', type=Path)
    opt = args.parse_args()
    report = check(opt.activate)
    if opt.output:
        with opt.output.open('x', encoding='utf8') as out:
            json.dump(report, out, indent=2)
