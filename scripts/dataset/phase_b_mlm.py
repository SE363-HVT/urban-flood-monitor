"""Run locally with cached vinai/phobert-base-v2. All indices are whitespace offsets."""
import json,random,re,torch
from pathlib import Path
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
for i,(x,row) in enumerate(zip(t,g)):
    if len(row)!=1 or len(x)>42 or re.search(r'quận|phường|huyện|#|Q\.|P\.|http|\d{4,}|[|@]', ' '.join(x),re.I):continue
    a,o,pol=row[0]
    j=a[0]+int(x[a[0]].lower()=='đường')
    if j==0 or x[j-1].lower()!='đường' or not all(w[0].isupper() and w.isalpha() for w in x[j:a[-1]+1]):continue
    choices=[s for s in streets if len(s.split())==a[-1]-j+1 and s.lower() not in ' '.join(x).lower()]
    if not choices or ',' in [x[k] for k in o]:continue
    y=x.copy()
    y[j:a[-1]+1]=rng.choice(choices).split()
    context=[k for k,w in enumerate(y) if k not in a+o and w.isalpha() and w.lower() not in {'đường','không','chưa','ngập','hết','rút','sẽ','có','đừng','đã'} and w.islower()]
    if not context:continue
    budget+=.15*(len(x)-len(a)-len(o))
    rng.shuffle(context)
    context.sort(key=lambda k:not synonyms(y[k]))
    mask=sorted(context[:max(1,round(budget)-used)])
    used+=len(mask)
    ids=tok(' '.join('<mask>' if k in mask else w for k,w in enumerate(y)))['input_ids']
    if len(ids)<250 and ids.count(64000)==len(mask):items.append((i,y,mask,ids))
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
(dest/'m3_inference.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
print(len(out))
