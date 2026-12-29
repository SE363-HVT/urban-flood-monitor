"""Blind parsing and validation. Inputs are text and raw model outputs only."""
from pathlib import Path
import json, time,re,collections,difflib
from scripts.dataset.step24_trace import priv,root,read,write,sha
from AI.adapters.semeval_v2_loader import align_text_triplets_to_indices,find_all_span_occurrences
from scripts.aste_audit_core import is_edge_punctuation,LOCATIVE_PREPS,inspect_line
def issue(x,lab):
    a,o,p=lab
    s=' '.join(x)+'####'+repr([(list(a),list(o),p)])
    return next((v['code'] for v in inspect_line(s,1)['issues'] if v['level']=='ERROR'),None)
pols={'NEG','NEU','POS'}
def surface(x,span):return ' '.join(x[i] for i in span)
def occurs(s,part):return ' '+part+' ' in ' '+s+' '
def parse(line):
    f=[z.strip() for z in line.split('|')]
    if len(f)==3 and all(f) and f[2] in pols:return f
def align(x,f):
    labs,_=align_text_triplets_to_indices(x,[f])
    if not labs:return None
    a,o,p=labs[0]
    return labs[0] if not set(a)&set(o) else None

def trim(x,a,o,p):
    for _ in range(4):
        if len(a)>1 and (is_edge_punctuation(x[a[0]]) or x[a[0]].casefold() in LOCATIVE_PREPS):a=a[1:]
        if len(a)>1 and is_edge_punctuation(x[a[-1]]):a=a[:-1]
        if len(o)>1 and is_edge_punctuation(x[o[0]]):o=o[1:]
        if len(o)>1 and is_edge_punctuation(x[o[-1]]):o=o[:-1]
    al=surface(x,a).lower();op=surface(x,o).lower()
    # Keep infrastructure and district names. Remove only administrative lead-ins.
    for pre in ['trên tuyến đường','tuyến đường','khu vực','hạ lưu','thượng lưu','tại','trên','thành phố','phường','xã','đoạn đường']:
        if al.startswith(pre+' ') and len(a)>len(pre.split()):
            n=len(pre.split())-int(pre.endswith('đường'))
            if x[a[n]][0].isupper() or pre.endswith('đường') or x[a[n]].lower() in {'cầu','đường','sông','chợ','hầm'}:
                a=a[n:];al=surface(x,a).lower()
    if a[0] and x[a[0]-1].lower() in {'đường','cầu','chợ','sông','trạm','kênh','hẻm'} and x[a[0]][0].isupper() and a[0]-1 not in o:
        a=(a[0]-1,)+a
    while len(o)>1 and x[o[-1]] in '.,!?;:…':o=o[:-1]
    while len(o)>1 and x[o[0]] in '.,!?;:…':o=o[1:]
    op=surface(x,o).lower()
    for pre in ['hiện tại','chiều nay','sáng nay','khiến','nên','do','gây','tình trạng','bị']:
        if op.startswith(pre+' ') and op[len(pre)+1:].startswith(('ngập','chết máy','hư hỏng','ùn tắc','nước dâng')):
            o=o[len(pre.split()):];op=surface(x,o).lower()
    if re.fullmatch(r'(?:hàng loạt |nhiều )?(?:xe máy|xe ô tô|ô tô|xe)(?: bị)? chết máy',op):o=o[-2:]
    if re.fullmatch(r'(?:nhiều )?(?:người dân|các phương tiện) (?:phải )?.+',op):
        n=op.index('dân ')+4 if 'dân ' in op else op.index('tiện ')+5
        o=o[len(op[:n].split()):]
    op=surface(x,o).lower()
    for tail in [' sau cơn mưa',' sau trận mưa',' do mưa',' vào lúc',' từ sáng nay',' sáng nay',' mọi người ơi',' luôn á',' nhé',' nha']:
        if tail in op and 'ngập' in op.split(tail)[0]:
            o=o[:len(op.split(tail)[0].split())];op=surface(x,o).lower()
    # Include adjoining negation or risk terms, never cross an aspect.
    if op.startswith(('ngập','bị ngập','chết máy','rút')):
        for left in ['có nguy cơ','có khả năng','không còn bị','không còn','chưa hết','có thể','nguy cơ','chưa','không','hết','chống','giảm']:
            n=len(left.split())
            prev=tuple(range(o[0]-n,o[0]))
            if prev[0]>=0 and not set(prev)&set(a) and surface(x,prev).lower()==left:
                o=prev+o;break
    op=surface(x,o).lower()
    clause=' '.join(x[max(0,o[0]-18):o[-1]+1]).lower().split(';')[-1]
    if re.search(r'cảnh báo|dự báo|nguy cơ|dự kiến|có thể|có khả năng|đề phòng|khuyến cáo',clause) or '?' in x:
        p='NEU'
    elif re.search(r'chưa (?:hết ngập|rút)|không thoát|vẫn ngập|chưa thể rút|không thể rút',op):p='NEG'
    elif re.search(r'không (?:còn )?(?:bị )?ngập|hết ngập|giảm ngập|chống ngập|ngăn ngập|thoát ngập|rút hết|đã rút|khơi thông',op):p='POS'
    elif p=='POS' and re.search(r'ngập sâu|ngập nặng|chết máy|tràn vào nhà|ngập lụt nghiêm trọng',op) and not re.search(r'hạn chế|giải quyết|khắc phục|ngăn|giảm',op):p='NEG'
    if op.startswith('gây ra ngập'):o=o[2:]
    elif op.startswith(('gây ngập','làm ngập','gây tăng nguy cơ ngập','làm tăng nguy cơ ngập')):o=o[1:]
    return a,o,p

def repair(x,f):
    # Bounded extraction of a contiguous source span. Never synthesize missing tokens.
    a,o,p=f
    if not find_all_span_occurrences(x,a):return None
    if find_all_span_occurrences(x,o):return None
    y=o.casefold().split()
    if len(y)<2:return None
    z=[w.casefold() for w in x]
    hits=difflib.SequenceMatcher(None,y,z,autojunk=False).get_matching_blocks()
    hit=max(hits,key=lambda b:b.size)
    if hit.size<2 or hit.size/len(y)<.5:return None
    part=' '.join(x[hit.b:hit.b+hit.size])
    if not re.search(r'ngập|nước|lụt|triều|dâng|rút|chết máy|kẹt|ùn|tắc|tràn|lội|lụt|chìm|quá tải|vượt|khơi thông|thoát',part,re.I):return None
    return align(x,[a,part,p])

def process(sent,output):
    x=sent.split();before=[];after=[];events=[];flags=[]
    for line in output.strip().splitlines():
        if not line.strip() or line.strip()=='[]':continue
        f=parse(line)
        flag=dict(format_error=not bool(f),verbatim_error=False,unaligned=False,duplicate=False)
        flags.append(flag)
        if not f:events.append('reject_format');continue
        flag['verbatim_error']=not all(occurs(sent,s) for s in f[:2])
        lab=align(x,f)
        if lab is None:
            flag['unaligned']=True
            lab=repair(x,f)
            if lab is None:events.append('reject_alignment');continue
            events.append('restore_fragment')
        elif lab in before:
            flag['duplicate']=True;events.append('reject_duplicate');continue
        else:before.append(lab)
        a,o,p=trim(x,*lab)
        if (a,o)!=lab[:2]:events.append('boundary')
        if p!=lab[2]:events.append('polarity')
        if not a or not o or set(a)&set(o):events.append('reject_overlap');continue
        forbidden=issue(x,(a,o,p))
        if forbidden:
            events.append('reject_'+forbidden);continue
        if (a,o,p) in after:events.append('reject_duplicate');continue
        after.append((a,o,p))
    return before,after,events,flags

def run(extra=None,last=None):
    inputs=read(priv/'blind.json')
    raw=list(map(json.loads,(priv/'raw.jsonl').read_text('utf8').splitlines()))
    out={q['id']:q for q in raw}
    assert len(out)==len(raw)==len(inputs)
    queue=[];records=[];remaining=[]
    for item in inputs:
        i=item['id'];row=out[i]
        v,w,events,flags=process(item['sentence'],row['text'])
        # New independent reading only when format, grounding or completion failed.
        retry=any(k.startswith('reject_') and k!='reject_duplicate' for k in events) or row['finish']!='stop' or any(f['format_error'] or f['unaligned'] for f in flags) or (not w and row['text'].strip()!='[]')
        if retry:
            queue.append(item)
            if extra is not None:
                again=extra[i]
                _,fixed,ev,_=process(item['sentence'],again['text'])
                if not w:w=fixed
                else:
                    for lab in fixed:
                        if all(lab[0]!=old[0] for old in w):w.append(lab)
                if not w and again['text'].strip()!='[]':
                    remaining.append(item)
                    if last is not None:
                        witness=last[i]
                        _,w,checks,_=process(item['sentence'],witness['text'])
                        events+=['ground_'+q for q in checks]
                        if not w and witness['text'].strip()!='[]':events.append('unresolved')
                events+=['second_'+q for q in ev]
        records.append(dict(id=i,raw_labels=v,verified=w,flags=flags,events=events,retry=retry))
    write(priv/'retry.json',queue)
    if extra is not None:
        assert set(extra)=={z['id'] for z in queue} and len(records)==1960
        write(priv/'ground.json',remaining)
        if remaining and last is None:
            print('need_ground',len(remaining))
            return records
        if last is not None:assert set(last)=={z['id'] for z in remaining}
        write(priv/'labels.json',records)
        write(root/'index_labels.json',{r['id']:dict(raw=r['raw_labels'],verified=r['verified']) for r in records})
    return records
if __name__=='__main__':
    import sys
    start=time.time()
    extra=None
    if '--final' in sys.argv:
        second=list(map(json.loads,(priv/'review.jsonl').read_text('utf8').splitlines()))
        extra={x['id']:x for x in second}
        assert len(extra)==len(second)
    last=None
    if '--ground' in sys.argv:
        third=list(map(json.loads,(priv/'ground.jsonl').read_text('utf8').splitlines()))
        last={x['id']:x for x in third}
        assert len(last)==len(third)
    data=run(extra,last)
    with (priv/'qc_runs.jsonl').open('a') as f:f.write(json.dumps(dict(start=start,end=time.time(),final=extra is not None))+'\n')
    print('retry',sum(r['retry'] for r in data))
