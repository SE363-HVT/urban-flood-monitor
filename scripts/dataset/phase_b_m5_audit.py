"""Analyze frozen pre-review predictions, without touching the 500-row sample."""
from collections import Counter
from scripts.dataset.phase_b_m5_check import *
from scripts.dataset.phase_b_build import dump,load

def assess():
    original=list(marked('m5'))
    outputs=load(work/'m5_second_read.json')
    assert outputs['source']==digest(Path(__file__).with_name('phase_b_m5.txt'))
    samples=load(work/'review_key.json')
    assert samples['hashes']['m5']==digest(work/'m5.json')
    frozen=load(work/'m5.json')
    assert json.loads(json.dumps([r for r in original if verify5(r)]))==frozen
    ids={r['source']:f'm5-{i}' for i,r in enumerate(frozen,1)}
    counts=Counter()
    rows=[]
    for row,c in zip(original,outputs['checks'],strict=True):
        assert row['source']==c['source'] and verify5(row)==c['rule_pass']
        pred=decode(c['prediction'])
        x=row['text'].split()
        target={(normalized(phrase(x,a)),normalized(phrase(x,o)),p) for a,o,p in row['labels']}
        if pred is None:case='unparsed'
        elif pred==target:case='equal'
        elif not target:case='spurious_on_empty'
        elif not pred:case='missed_sentence'
        elif {t[:2] for t in target}=={t[:2] for t in pred}:case='polarity_only'
        elif len(target)!=len(pred):case='count'
        else:case='span_or_pair'
        counts[case]+=1
        key=ids.get(row['source'])
        rows.append(dict(source=row['source'],id=key,review_sample=key in samples['ids']['m5'],category=case))
    assert sum(counts.values())==126 and sum(r['review_sample'] for r in rows)==100
    dump(work/'m5_disagreements.json',dict(counts=dict(counts),rows=rows))
    print(counts)
if __name__=='__main__':assess()
