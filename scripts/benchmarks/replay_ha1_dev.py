"""Compare the complete HA1 dev predictions by indexed triples, without copying raw texts."""
import argparse
import json
from pathlib import Path
import torch
from scripts.benchmarks.install_ha1 import verify, REV
from scripts.dataset.phase_b_m5_check import predict, work
from scripts.eval.error_analysis_aste import load_semeval_file, aligned_predictions, compute_sentence_stats, summarize_stats
from AI.adapters.semeval_v2_loader import parse_semeval_v2_surface_string, align_text_triplets_to_indices
from bigdata.ai_service.semeval_v2_adapter import PhoBertSemEvalASTEPredictor


def main(output):
    pair = verify()
    torch.set_num_threads(4)
    texts, gold = load_semeval_file(Path('data/processed/aste_frozen_v2_real_only/dev_triplets.txt'))
    if len(texts) != 688:
        raise ValueError('Unexpected dev set')
    result = dict(revision=REV, split='dev', rows=len(texts))
    for name in ['bartpho_syllable', 'phobert_base_v2']:
        ref = aligned_predictions(Path('results/v2_experiments/main_table') / f'{name}_allsyn_dev_pred.txt', texts)
        if name.startswith('bart'):
            outputs, result['versions'] = predict([' '.join(x) for x in texts], Path(pair['bartpho']),
                                                   max_length=216, no_repeat_ngram_size=0)
            preds = [align_text_triplets_to_indices(x, parse_semeval_v2_surface_string(y, '|'))[0]
                     for x, y in zip(texts, outputs, strict=True)]
        else:
            model = PhoBertSemEvalASTEPredictor(pair['phobert'], device='cpu')
            preds = [model.predict_indexed(x)[0] for x in texts]
        diff = [i for i, (a, b) in enumerate(zip(ref, preds, strict=True)) if set(a) != set(b)]
        result[name] = dict(different_indices=diff, matched=len(texts)-len(diff),
                            reference=summarize_stats(compute_sentence_stats(gold, ref))['triplet_strict'],
                            cpu=summarize_stats(compute_sentence_stats(gold, preds))['triplet_strict'])
        print(name, result[name], flush=True)
    with output.open('x', encoding='utf8') as stream:
        json.dump(result, stream, indent=2)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=work / 'ha1_dev.json')
    main(parser.parse_args().output)
