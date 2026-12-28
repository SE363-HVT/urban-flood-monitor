"""Additional exploratory pairs. Only identical text inputs, independent events, no background votes."""
from pathlib import Path
import os,json,sys,hashlib,collections,shutil
from scripts.eval.evaluate_veracity_logreg import CachedVeracityChecker
from core.gazetteer import match_hotspot
out=Path(os.environ['RN_OUT'])
work=Path(os.environ['RN_WORK'])
cache=work/'weather-extra.json'
if not cache.exists():shutil.copyfile(out.parents[1]/'.open_meteo_cache.json',cache)
checker=CachedVeracityChecker(cache)
results=[]
for row in json.loads((out/'extra_sample.json').read_bytes())['rows']:
    rec=json.loads(Path(row['source']).read_text(encoding='utf-8-sig'))[row['index']]
    t=rec[row['field']].strip()
    assert hashlib.sha256(t.encode()).hexdigest()==row['text_sha256']
    checker.recent_events.clear()
    v=checker.verify_event(dict(id=str(row['id']),text=t,location=match_hotspot(t),create_time=row['timestamp'],crawler_source='simulation_replayer'))['veracity']
    assert v['content_check']['source']=='friend_multimodal_ai'
    results.append(dict(id=row['id'],label=row['label'],status=v['status'],weather=v['weather_check'].get('score'),
                        content=v['content_check']['content_score'],verified=v['weather_check']['checked']))
checker.save_disk_cache()
print(collections.Counter((r['label'],r['status']=='confirmed') for r in results))
with (out/f'extra_{sys.argv[1]}.json').open('x',encoding='utf8') as h:json.dump(results,h,indent=2)
