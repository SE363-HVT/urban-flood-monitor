"""Descriptive sensitivity check only. Does not create an M6 training split."""
import random
import json
from collections import Counter
from scripts.dataset.phase_b_pack import work, load, norm, ks


def capacity():
    order = load(work/'verified_m1_m5_40e7ae7.json')['rank_dev_only'][:3]
    pools = {n:load(work/'release_v1'/(n+'.json')) for n in order}
    results = {}
    for group in [[n] for n in order] + [order[:2],order]:
        rows = sum((pools[n] for n in group), [])
        if len({norm(r['text']) for r in rows}) != len(rows):
            raise ValueError('Duplicates')
        tests = []
        for seed in range(100):
            rng = random.Random(seed)
            sample = sum((rng.sample(pools[n],120//len(group)) for n in group),[])
            tests.append(ks(sample))
        results['+'.join(group)] = dict(available=len(rows),full_ks=ks(rows),
            polarity_counts=dict(Counter(t[2] for r in rows for t in r['labels'])),
            min_ks=min(tests),max_ks=max(tests),passed=sum(x < .25 for x in tests),ks_by_seed=tests)
    return results


if __name__ == '__main__':
    result=capacity()
    with (work/'m6_capacity_40e7ae7.json').open('x') as f:
        json.dump(result,f,indent=2)
