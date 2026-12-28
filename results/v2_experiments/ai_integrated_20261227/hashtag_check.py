"""Check collision handling and actual hit frequency. Synthetic cases are not a labeled population."""
import json, re, unicodedata, hashlib
from pathlib import Path
from unittest.mock import patch
from replay_ai import save
from core import gazetteer as g

def resolve(text):
    m=g.match_hotspot(text) or {}
    return {key:m.get(key) for key in ['precision','ward','street','resolution_reason']}

idx,units,outside=g._joined_admin_index()
expected={
    "#hunglongbinhchanh":"Xã Hưng Long", "#HưngLongBìnhChánh":"Xã Hưng Long",
    "#binhchanhhunglong":"Xã Hưng Long", "#binhchieuthuduc":"Phường Tam Bình",
    "#phuongtambinh":"Phường Tam Bình", "#xathanhan":None, "#cuchicuchi":None,
    "#mualanhnhunglongnguoiamap":None, "#hunglongbinhchanhx":None, "#hunglong":None,
    "#hunglongbinhchanh #binhchieuthuduc":None, "Hà Nội #hunglongbinhchanh":None,
    "#hunglongbinhchanh #hanoi":None, "abc#hunglongbinhchanh":None,
    "https://example.invalid/#hunglongbinhchanh":None,
}
checks={}
for tag,ward in expected.items():
    match=resolve(tag)
    checks[tag]=dict(expected=ward,actual=match)
    assert match['ward']==ward and not match['street'], (tag,match)
for text in ['#tphcm','#saigon','#tongocvan','#lehongphong','Đường Trần Hưng Đạo, Vũng Tàu #hunglongbinhchanh','Đường Tô Ngọc Vân, Thủ Đức #hunglongbinhchanh','#hunglongbinhchanh #tphcm']:
    with patch.object(g,'_joined_admin_match',return_value=None):
        before=resolve(text)
    checks[text]=dict(original=before,actual=resolve(text))
    assert before==checks[text]['actual'], (text, before, checks[text])
n=0
matches=[]
files={}
for path in sorted(Path('data/raw/episodes').glob('*/*_raw.json')):
    files[path.as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
    for i,rec in enumerate(json.loads(path.read_text(encoding='utf-8-sig'))):
        text=unicodedata.normalize('NFC',str(rec.get('text') or rec.get('title') or ''))
        tags=re.findall(r'(?<![\w/])#(\w+)',text)
        n+=len(tags)
        hits=[tag for tag in tags if tag.isalnum() and g.name_key(tag) in idx]
        if not hits:continue
        with patch.object(g,'_joined_admin_match',return_value=None):
            before=resolve(text)
        after=resolve(text)
        matches.append(dict(file=path.as_posix(),index=i,tags=hits,original=before,actual=after))
        if before['precision']:assert before==after
print(len(checks),len(files),n,len(matches),sum(m['actual']!=m['original'] for m in matches))
save('hashtag.json',dict(cases=checks,keys=len(idx),collisions={k:sorted(v) for k,v in idx.items() if len(v)>1},
                         file_hashes=files,occurrences=n,matches=matches))
