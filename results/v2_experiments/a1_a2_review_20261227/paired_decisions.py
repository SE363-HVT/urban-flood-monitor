"""Re-evaluate the same located Spark messages with the stored weather. Unlocated = no alert."""
from sample import *
import sys,os,importlib.abc,importlib.util
sys.path.insert(0,str(here/'v4'))
version,cohort=sys.argv[1:3]
folder=here/cohort
work=Path(os.environ['RN_WORK'])
if version in ('v3','v4'):
    old=work/('review_original' if version=='v3' else 'review_v4')
    checks=read(here.parent/'ai_integrated_20261227/final/stream_inputs.json' if version=='v3' else here/'frozen_code.json')
    class Snapshot(importlib.abc.MetaPathFinder,importlib.abc.Loader):
        modules={'pipeline.event_processor','pipeline.veracity_checker','pipeline.incident_score','core.gazetteer'}
        def find_spec(self,fullname,path,target=None):
            if fullname in self.modules:
                return importlib.util.spec_from_loader(fullname,self)
        def exec_module(self,module):
            f=module.__name__.replace('.','/')+'.py'
            src=(old/f).read_bytes()
            assert hashlib.sha256(src).hexdigest()==checks[f]
            module.__file__=str(Path(f).resolve())
            exec(compile(src,module.__file__,'exec'),module.__dict__)
    sys.meta_path.insert(0,Snapshot())
from replay_ai import health,summarize
from pipeline.veracity_checker import VeracityChecker
health()
rows=read(folder/'stream.json')['rows']
recorded=read(folder/'features.json')
pool=read(here/('sample.json' if cohort=='later' else 'reserve.json'))['rows']
sample_rows={x['id']:x for x in pool}
verifier=VeracityChecker()
events=[]
weather={}
for rec in recorded:
    uid=rec['id']
    t=get(sample_rows[uid])
    if rec['cleaned']:t=" ".join(unicodedata.normalize("NFC",t).split())
    assert hash_text(t)==rec['text_sha256']
    ev=dict(id=uid,canonical_id='sim_'+uid,text=t,location=rec['location'],create_time=rec['create_time'],historical_timestamp=rec['historical_timestamp'],crawler_source='simulation_replayer')
    events.append(ev)
    loc=ev['location']
    key=(loc['lat'],loc['lon'],ev['historical_timestamp'],rec['tidal'])
    assert weather.setdefault(key,rec['weather'])==rec['weather']
def fixed(lat,lon,timestamp,is_tidal=False):
    return dict(weather[lat,lon,timestamp,is_tidal])
verifier.check_weather_plausibility=fixed
verified=verifier.verify_stream_batch(events)
db={e['id']:e['veracity'] for e in verified}
results=[]
for r in rows:
    x=db.get(r['id'])
    if x:
        assert x['content_check']['source']=='friend_multimodal_ai'
        if version=='v4' and cohort=='later':
            assert r['status']==x['status'] and r['scores']==x['component_scores'],r['id']
        if version=='v5' and cohort=='independent':
            assert r['status']==x['status'] and r['scores']==x['component_scores'],r['id']
    results.append(dict(id=r['id'],is_real_flood=r['is_real_flood'],status=x['status'] if x else 'not_served',components=x['component_scores'] if x else None))
metrics=summarize([x for x in results if x['is_real_flood'] is not None])
print(version,cohort,metrics['confirmed'])
write(cohort+'/decision_'+version+'.json',dict(metrics=metrics,rows=results))
