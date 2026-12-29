from scripts.dataset.phase_b_m6_review import *
from scripts.dataset.phase_b_m5_check import predict,decode,normalized
from scripts.benchmarks.install_ha1 import ROOT,valid,inventory,REV
if (dest/'diagnostic.json').exists():raise FileExistsError('Preserve the previous diagnostic')
assert all(valid(i,p) for i,p in inventory())
rows=load(dest/'rows.json')
sample=random.Random(42).sample([r for r in rows if r['method']=='m5' and r['configs']],100)
raw,versions=predict([r['text'] for r in sample],ROOT/'bartpho',max_length=216,no_repeat_ngram_size=0)
results=[]
for r,y in zip(sample,raw,strict=True):
    expected={(normalized(a),normalized(o),p) for a,o,p in [triple(r['text'].split(),l) for l in r['labels']]}
    results.append(dict(id=r['id'],prediction=y,match=decode(y)==expected))
print(sum(r['match'] for r in results))
dump(dest/'diagnostic.json',dict(sha256=digest(dest/'rows.json'),revision=REV,versions=versions,results=results))
