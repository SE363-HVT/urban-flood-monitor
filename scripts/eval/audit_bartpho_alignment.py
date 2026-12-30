"""Audit Table 5 BARTpho alignment. Never write raw text or change benchmark files."""
import argparse
import ast
import json
from pathlib import Path

from AI.adapters.semeval_v2_loader import (
    align_text_triplets_to_indices, parse_semeval_v2_surface_string,
)
from scripts.dataset.step24_trace import root, read, lines

BENCH = root.parent / 'benchmark_h1_h6'


def verify_row(row, index, exported):
    sentence, labels = exported.rsplit('####', 1)
    if row['line_idx'] != index or row['tokens'] != sentence.split():
        raise ValueError(f'Source mismatch at row {index}')
    proposed = parse_semeval_v2_surface_string(row['raw_output'], delimiter='|')
    aligned, missed = align_text_triplets_to_indices(row['tokens'], proposed)
    expected = {(tuple(a), tuple(o), p) for a, o, p in ast.literal_eval(labels)}
    if set(aligned) != expected or missed != row['unaligned_count']:
        raise ValueError(f'Alignment mismatch at row {index}')
    return missed


def audit(raw_dir=None):
    results = {}
    for i in range(1, 7):
        key = f'bartpho_syllable_h{i}'
        metrics = read(BENCH / f'{key}_metrics.json')
        score = metrics['Triplet_Strict_Match']
        n = metrics['Unaligned_Predicted_Triplets']
        denom = score['Gold'] + score['Predicted']
        adjusted = round(200 * score['Correct'] / (denom + n), 2)
        saved = read(root / 'audit_table5.json')['runs'][key]
        if adjusted != saved['strict_if_unaligned_counted_as_fp'] or n != saved['unaligned_test']:
            raise ValueError(f'Metrics mismatch for {key}')
        out = dict(exported=score['Predicted'], unaligned=n, strict=score['F1'],
                   strict_with_extra_fp=adjusted)
        if raw_dir is not None:
            raw = lines(raw_dir / f'{key}_predictions.jsonl')
            exported = lines(BENCH / f'{key}_test_pred.txt')
            if len(raw) != 688 or len(exported) != 688:
                raise ValueError(f'Expected 688 rows for {key}')
            counts = [verify_row(json.loads(row), j, exported[j]) for j, row in enumerate(raw)]
            if sum(counts) != n:
                raise ValueError(f'Count mismatch for {key}')
            out['unaligned_by_zero_based_row'] = counts
        results[key] = out
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw-dir', type=Path, help='Folder with all six original test JSONL files')
    args = parser.parse_args()
    print(json.dumps(audit(args.raw_dir), indent=2))
