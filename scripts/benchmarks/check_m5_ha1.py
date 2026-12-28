"""Paired diagnostic on all 126 M5 texts, with no change to inclusion or votes."""
from pathlib import Path
import argparse
import json
from scripts.benchmarks.install_ha1 import ROOT, REV, inventory, valid
from scripts.dataset.phase_b_m5_check import predict, decode, marked, phrase, normalized, work


def summarize(rows, checks):
    from collections import Counter
    counts = Counter()
    for r, check in zip(rows, checks, strict=True):
        words = r['text'].split()
        target = {(normalized(phrase(words, a)), normalized(phrase(words, o)), p)
                  for a, o, p in r['labels']}
        pred = decode(check['output'])
        if pred is None:
            case = 'unparsed'
        elif pred == target:
            case = 'equal'
        elif not target:
            case = 'spurious_on_empty'
        elif not pred:
            case = 'missed_sentence'
        elif {t[:2] for t in target} == {t[:2] for t in pred}:
            case = 'polarity_only'
        elif len(target) != len(pred):
            case = 'count'
        else:
            case = 'span_or_pair'
        counts[case] += 1
    return dict(counts)


def main(output_path):
    for item, file in inventory():
        if file.parent.name == 'bartpho' and not valid(item, file):
            raise ValueError(f'Invalid {file.name}')
    rows = list(marked('m5'))
    if len(rows) != 126:
        raise ValueError('M5 inputs changed')
    before = json.loads((work / 'm5_second_read.json').read_bytes())['checks']
    texts = [r['text'] for r in rows]
    raw, versions = predict(texts, ROOT / 'bartpho', max_length=216, no_repeat_ngram_size=0)
    checks = []
    for r, output, old in zip(rows, raw, before, strict=True):
        if r['source'] != old['source']:
            raise ValueError('M5 order changed')
        words = r['text'].split()
        gold = {(normalized(phrase(words, a)), normalized(phrase(words, o)), p)
                for a, o, p in r['labels']}
        pred = decode(output)
        checks.append(dict(source=r['source'], empty=not gold, legacy=decode(old['prediction']) == gold,
                           ha1=pred == gold, invalid=pred is None, output=output))
    print(summarize(rows, checks))
    result = dict(revision=REV, versions=versions, checks=checks)
    with output_path.open('x', encoding='utf8') as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False)
    for label in ('legacy', 'ha1'):
        print(label, sum(c[label] for c in checks), 'empty matched',
              sum(c[label] and c['empty'] for c in checks))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=work / 'm5_ha1_surface.json')
    main(parser.parse_args().output)
