"""Independent text-only predictions for triage. Never select a training row using the evaluated model."""
from pathlib import Path
import json, re, hashlib, unicodedata
from scripts.dataset.phase_b_build import marked, work, digest, verify5, phrase

def normalized(s):
    return ' '.join(unicodedata.normalize('NFC',s).casefold().split())

def decode(s):
    if normalized(s) in {'none','[]'}: return set()
    result=set()
    for item in s.split(';'):
        parts=[x.strip() for x in item.strip().removeprefix('(').removesuffix(')').split('|')]
        if len(parts)!=3 or not all(parts) or parts[-1].upper() not in {'POS','NEG','NEU'}:
            return None
        result.add((normalized(parts[0]),normalized(parts[1]),parts[2].upper()))
    return result or None

def predict(texts,ck, *, max_length=160, no_repeat_ngram_size=3):
    import torch,transformers
    from transformers import BartphoTokenizer,AutoModelForSeq2SeqLM
    torch.set_num_threads(4)
    tok=BartphoTokenizer.from_pretrained(str(ck),local_files_only=True)
    model=AutoModelForSeq2SeqLM.from_pretrained(str(ck),local_files_only=True).eval()
    outputs=[]
    with torch.inference_mode():
        for i in range(0,len(texts),8):
            inputs=tok(texts[i:i+8],padding=True,truncation=True,max_length=256,return_tensors='pt')
            y=model.generate(input_ids=inputs.input_ids,attention_mask=inputs.attention_mask,max_length=max_length,num_beams=4,early_stopping=True,no_repeat_ngram_size=no_repeat_ngram_size)
            outputs.extend(tok.batch_decode(y,skip_special_tokens=True))
            if i==0: print(outputs[:2],flush=True)
    return outputs,dict(transformers=transformers.__version__,torch=torch.__version__)

def main():
    ck=Path('AI/bartpho/syllable_base/finetune/checkpoints/best_aste_model')
    rows=list(marked('m5'))
    raw,versions=predict([r['text'] for r in rows],ck)
    checks=[]
    for r,s in zip(rows,raw,strict=True):
        x=r['text'].split()
        gold={(normalized(phrase(x,a)),normalized(phrase(x,o)),p) for a,o,p in r['labels']}
        pred=decode(s)
        status='unparsed' if pred is None else 'same' if pred==gold else 'different'
        checks.append(dict(source=r['source'],rule_pass=verify5(r),prediction=s,status=status))
    report=dict(versions=versions,checkpoint=digest(ck/'model.safetensors'),source=digest(Path(__file__).with_name('phase_b_m5.txt')),checks=checks)
    (work/'m5_second_read.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':main()
