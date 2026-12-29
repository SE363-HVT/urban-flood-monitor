"""Run locally with cached vinai/phobert-base-v2. All indices are whitespace offsets."""
import json,random,re,torch
from pathlib import Path
folder=Path('results/v2_experiments/phase_b/m6_review_v1')
folder.mkdir(exist_ok=True)
if (folder/'m3_inference.json').exists():raise FileExistsError('Preserve the previous inference')
from core.gazetteer import STREET_HOTSPOTS
from scripts.eval.error_analysis_aste import load_semeval_file
from transformers import AutoModelForMaskedLM,AutoConfig

cache=Path.home()/'.cache/huggingface/hub/models--vinai--phobert-base-v2/snapshots'
p=next(cache.glob('*/model.safetensors')).parent
from transformers import PhobertTokenizer
tok=PhobertTokenizer(vocab_file=str(next(cache.glob('*/vocab.txt'))),merges_file=str(next(cache.glob('*/bpe.codes'))))
config=AutoConfig.from_pretrained(str(next(cache.glob('*/config.json')).parent),local_files_only=True)
model=AutoModelForMaskedLM.from_pretrained(str(p),config=config,local_files_only=True).eval()

assert tok.mask_token_id==64000 and len(tok)==config.vocab_size
torch.set_num_threads(4)
rng=random.Random(42)
t,g=load_semeval_file(Path('data/processed/aste_frozen_v2_real_only/train_triplets.txt'))
streets=sorted({h['street'][6:] for h in STREET_HOTSPOTS if h.get('street','').startswith('Đường ') and all(w.isalpha() for w in h['street'].split())})
groups=[{'sáng','chiều','tối','trưa'},{'qua','nay'},{'tuyến','con'},{'nhiều','các'},{'lớn','to'},{'khu','vùng'},{'sâu','nặng'},{'người','dân'},{'ô','xe'}][:5]
def synonyms(w):
    return next((group-{w} for group in groups if w in group),set())
items=[]
budget=0.0
used=0
from itertools import zip_longest
dest=Path('results/v2_experiments/phase_b')
old=json.loads((dest/'release_v1/m3.json').read_bytes())
families=[]
groups=[{'lớn','to'},{'tuyến','con'}]
for k in [0,1,2,4,6,7,8,9,10,11,12,13,14,15,16,17,18,20,21,22,23,24,25,26,28,29,30,33,36,37,39,40,41,42,43,45,48,50,51,52,55,58,63,64,65,66,67,68,69,70,71,72,75,76,77,78,80,81,82,83,84,85,88,89,90,93,94,97,98,99,100,102,106,108,109,110,111,112,113,115,116,117,118,119,120]:
    r=old[k]
    i=r['source']
    x=t[i]
    (a,o,pol),=g[i]
    j=a[0]+int(x[a[0]].lower()=='đường')
    choices=[s for s in streets if len(s.split())==a[-1]-j+1 and s.lower() not in ' '.join(x).lower()]
    rng.shuffle(choices)
    families.append([(i,j,street) for street in choices])
for arg in (arg for batch in zip_longest(*families) for arg in batch if arg):
    i,j,street=arg
    x=t[i]
    (a,o,pol),=g[i]
    y=x.copy()
    y[j:a[-1]+1]=street.split()
    context=[k for k,w in enumerate(y) if k not in a+o and w.isalpha() and w.lower() not in {'đường','không','chưa','ngập','hết','rút','sẽ','có','đừng','đã'} and w.islower()]
    if not context:continue
    budget+=.15*(len(x)-len(a)-len(o))
    rng.shuffle(context)
    context.sort(key=lambda k:not synonyms(y[k]))
    mask=sorted(context[:max(1,round(budget)-used)])
    used+=len(mask)
    ids=tok(' '.join('<mask>' if k in mask else w for k,w in enumerate(y)))['input_ids']
    if len(ids)<250 and ids.count(64000)==len(mask):items.append((i,y,mask,ids))
print(len(items),flush=True)
out=[]
with torch.inference_mode():
    for start in range(0,len(items),8):
        batch=items[start:start+8]
        width=max(len(r[3]) for r in batch)
        ids=torch.tensor([r[3]+[1]*(width-len(r[3])) for r in batch])
        logits=model(ids,attention_mask=ids.ne(1).long()).logits
        for b,(i,y,mask,_) in enumerate(batch):
            top=logits[b,ids[b]==64000].topk(24).indices.tolist()
            for k,options in zip(mask,top):
                words=tok.convert_ids_to_tokens(options)
                y[k]=next((w for w in words if w in synonyms(y[k])),y[k])
            out.append(dict(source=i,text=' '.join(y),mask=mask,revision=p.name))
dest=Path('results/v2_experiments/phase_b')
(dest/'m6_review_v1/m3_inference.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
print(len(out))
