"""Additional checks only. Does not change the running resolver or re-label any sample."""
import re, json, unicodedata
from collections import defaultdict, Counter
from pathlib import Path
from replay_ai import audit, geo, ev, read, save, out, source, summarize, files
from core.admin_resolver import DISTRICT_OLD_TO_NEW
from core.gazetteer import match_hotspot, mentions_outside_service_area
from core.road_geometry import name_key
from pipeline.veracity_checker import compute_calibrated_veracity_probability
from unittest.mock import patch

# Only an exact concatenation of a known commune + its parent district may supply
# a ward-level fallback. Never infer a street or split a hashtag by substrings.
keys=defaultdict(set)
for district, table in DISTRICT_OLD_TO_NEW.items():
    for alias, official in table.items():
        if alias.isnumeric() or len(alias.replace(' ',''))<4:continue
        for first, second in [(alias,district),(district,alias)]:
            keys[(first+second).replace(' ','')].add(official)
def tags(text):
    return [name_key(t).replace(' ','') for t in re.findall(r'(?<![\w/])#(\w+)',unicodedata.normalize('NFC',text))]
def try_extra(text, old):
    if old and old.get('precision') not in (None,'unresolved'):return old
    found=set()
    for t in tags(text):
        if t in keys:found.update(keys[t])
    if len(found)!=1 or mentions_outside_service_area(text):return old
    ward=next(iter(found))
    new=match_hotspot(text+' '+ward)
    if new and new['precision']=='ward' and new.get('ward')==ward:return new
    return old
def main():
    locked=read(source/'geolocation_200_ci.json')['candidate']['predictions']
    assert locked==read(out/'a1.json')['predictions']
    a1={r['id']:r for r in locked}
    rows=list(geo.review_rows(audit('geolocation')))
    diffs=[]
    for row in rows:
        old=a1[row['id']]
        new=try_extra(row['text'],dict(precision=old['level'],ward=old.get('ward')))
        if new['precision']!=old['level']:
            diffs.append(dict(id=row['id'],old=old['level'],new=new['precision'],ward=new['ward'],
                level_matches=new['precision']==row['level'],ward_matches=new['ward']==row.get('ward')))
    counts=Counter()
    examples=[]
    for path in sorted(Path('data/raw/episodes').glob('*/*_raw.json')):
        for idx,rec in enumerate(json.loads(path.read_text(encoding='utf-8-sig'))):
            text=str(rec.get('text') or rec.get('title') or '')
            tt=tags(text)
            counts.update(tt)
            if not any(t in keys for t in tt):continue
            old=match_hotspot(text) or {}
            new=try_extra(text,old)
            examples.append(dict(file=path.name,index=idx,tags=[t for t in tt if t in keys],
                original_level=old.get('precision'),proposed_level=new.get('precision'),ward=new.get('ward')))
    cases=[]
    for t in ['#hunglongbinhchanh','#HưngLongBìnhChánh','#hung_long_binh_chanh','#binhchanhhunglong',
              '#binhchieuthuduc','#mualanhnhunglongnguoiamap','#hunglongbinhchanhx','#hunglong',
              '#tphcm','#saigon','#tongocvan','#lehongphong','#hunglongbinhchanh #binhchieuthuduc',
              'Hà Nội #hunglongbinhchanh','Đường Trần Hưng Đạo, Vũng Tàu #hunglongbinhchanh']:
        old=match_hotspot(t) or {}
        new=try_extra(t,old)
        cases.append([t,old.get('precision'),new.get('precision'),new.get('ward')])
    assert all(c[3]=='Xã Hưng Long' for c in cases[:4]) and all(c[1]==c[2] for c in cases[5:])
    info=dict(serialized_a1_matches_locked=True,comparison_note='a1.json boolean compared Python tuple pins with JSON lists before normalization. Compare serialized predictions instead.',
        prototype_scope='offline only, existing unresolved only; no new street pins',corpus_tag_occurrences=sum(counts.values()),
        unique_normalized=len(counts),real_examples=examples,changed_a1=diffs,probes=cases)
    print(info)
    # Control for the media flag: keep simulation text, weather, consensus and weights identical.
    ai={x['id']:x for x in read(out/'a2.json')['rows']}
    checker=ev.vc_mod.VeracityChecker()
    control=[]
    with patch.object(ev.vc_mod,'AI_MICROSERVICE_URL','offline://disabled'):
        for row in geo.review_rows(audit('veracity')):
            x=ai[row['id']]
            content=checker.evaluate_content_ai(dict(text=row['text'],crawler_source='simulation_replayer'))['content_score']
            p=round(compute_calibrated_veracity_probability(content,x['weather_score'],x['consensus_score']),2)
            s=('rejected' if content<=.20 else 'confirmed' if p>=.75 or x['evidence_count']>=3 else
               'suspect' if p>=.5 else 'unverified' if p>=.35 else 'rejected')
            control.append(dict(id=row['id'],is_real_flood=x['is_real_flood'],status=s,content_score=content,confidence=p))
    assert files()==read(out/'inputs.json')
    compare=dict(text_only_control=summarize(control),fp_by_type=dict(Counter(x['subtype'] for x in ai.values()
                    if not x['is_real_flood'] and x['status']=='confirmed')),
                 triplets_equal_confirmed=sum((x['triplets']>0)==(x['status']=='confirmed') for x in ai.values()))
    print(compare)
    save('checks.json',dict(geolocation=info,veracity=compare,control_rows=control))
if __name__=='__main__':main()
