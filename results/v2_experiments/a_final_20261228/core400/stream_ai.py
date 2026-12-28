"""Replay both archives through isolated Kafka/Redis. Set RN_WORK, RN_OUT and PYTHONPATH.
Run in a fresh workspace with dedicated empty servers only. No crawler or live social media.
"""
import os, time, threading, sys, tempfile, urllib.request, json
from collections import Counter
from pathlib import Path
from http.server import ThreadingHTTPServer
while not (Path(os.environ["RN_WORK"])/"dec7_ready").exists(): time.sleep(1)
from replay_ai import files, audit, geo, ev, health, save, read, out, source, summarize
from kafka.admin import KafkaAdminClient, NewTopic
from bigdata.streaming.structured_flood_stream import StructuredFloodStream, processing, HourlyReportCounts
from bigdata.producers import social_producer as social
from dashboard import server as dash
import redis
from uuid import uuid4

def main():
    h=health()
    import hashlib
    snap=files()
    for name in ['bigdata/streaming/media_enrichment.py','bigdata/streaming/spark_flood_processor.py','bigdata/streaming/structured_flood_stream.py','pipeline/multimodal_streamer.py','pipeline/spatio_temporal_clusterer.py','dashboard/server.py','dashboard/index.html']:
        snap[name]=hashlib.sha256(Path(name).read_bytes()).hexdigest()
    if (out/'stream_inputs.json').is_file():
        assert snap==read(out/'stream_inputs.json')
    else:
        save('stream_inputs.json',snap)
    broker=os.environ['KAFKA_BOOTSTRAP_SERVERS']
    assert broker=='127.0.0.1:9092' and processing.REDIS_PORT==dash.REDIS_PORT==16405
    cache=redis.Redis(host='127.0.0.1',port=16405,decode_responses=True)
    if cache.dbsize(): raise RuntimeError('Use fresh Redis')
    topic='rn-'+uuid4().hex
    with KafkaAdminClient(bootstrap_servers=broker) as admin:
        from kafka.errors import CoordinatorNotAvailableError, NotCoordinatorError
        for attempt in range(12):
            try:
                admin.list_group_offsets(topic)
                break
            except (CoordinatorNotAvailableError, NotCoordinatorError):
                if attempt == 11:raise
                time.sleep(1)
        admin.create_topics([NewTopic(topic,3,1)])
    root=Path(tempfile.mkdtemp(dir=os.environ['RN_WORK']))
    print('workspace',root,'topic',topic,flush=True)
    data=root/'data'
    data.mkdir()
    processing.DATA_DIR=str(data)
    processing.LAKEHOUSE_DIR=str(data/'lakehouse/flood_events')
    processing.STREAM_STATE_FILE=str(data/'live_stream_state.json')
    processing.DLQ_FILE=str(data/'dlq.jsonl')
    processing.CHECKPOINT_DIR=str(data/'lakehouse/_checkpoints/native_stream')
    social.ROOT_DIR=dash.ROOT_DIR=str(root)
    dash.GLOBAL_STATE['mode']='simulation'
    rows=list(geo.review_rows(audit('geolocation')+audit('veracity')))
    originals={f:read(Path(f)) for f in {x['source_file'] for x in rows}}
    events=[]
    for x in rows:
        rec=originals[x['source_file']][x['record_index']]
        hist=x.get('timestamp') or ev.parse_timestamp(rec)
        events.append(dict(id=x['id'],canonical_id='sim_'+x['id'],text=x['text'],platform=x['platform'],
                           historical_timestamp=hist,crawler_source='simulation_replayer',media_type='text'))
    os.chdir(root)
    stream=StructuredFloodStream('simulation')
    # Hold the historical observations constant. Every lookup must match
    # coordinates, source timestamp and tidal classification, including duplicates.
    from threading import Lock
    observations=read(out/'weather.json')
    weather={tuple(x['key']):x['result'] for x in observations.values()}
    hits=Counter()
    lock=Lock()
    original_weather=stream.veracity_checker.check_weather_plausibility
    def cached_weather(lat,lon,timestamp,is_tidal=False):
        key=(lat,lon,timestamp,is_tidal)
        if key not in weather:return original_weather(lat,lon,timestamp,is_tidal)
        value=weather[key]
        with lock:hits[key]+=1
        return dict(value)
    stream.veracity_checker.check_weather_plausibility=cached_weather
    stream.spark.sparkContext.setLogLevel("ERROR")
    server=ThreadingHTTPServer(('127.0.0.1',8050),dash.HeatmapRequestHandler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        assert stream.redis_client is not None
        roll=HourlyReportCounts(stream.spark,stream.delta_path,root/'hourly',root/'hourly-checkpoint')
        roll.prepare()
        producer=social.SocialKafkaProducer(broker)
        assert producer.producer is not None
        # Avoid using an existing crawler's state for fallback or consuming an unrelated topic.
        t0=time.time()
        ordered=sorted(events,key=lambda e:e['historical_timestamp'] or 0)
        for i,e in enumerate(ordered):
            e['create_time']=int(t0)-(len(events)-i)*60
            assert producer.publish_event(topic,e)
        producer.producer.flush()
        assert not producer.buffered_count
        producer.producer.close()
        print('Published',len(events),flush=True)
        query=stream.start_query(broker,[topic],topic,available_now=True)
        if not query.awaitTermination(1000): raise TimeoutError('Spark did not finish')
        progress=[dict(batch=int(b['batchId']),input=int(b['numInputRows']),duration_ms=int(b['durationMs']['triggerExecution'])) for b in query.recentProgress if b['numInputRows']]
        print('progress',progress,flush=True)
        frame=stream.spark.read.format('delta').load(stream.delta_path.as_uri())
        records=[json.loads(x.report_json) for x in frame.select('report_json').collect()]
        db={e['id']:e for e in records}
        assert len(db)==len(records)
        print('delta',len(db),flush=True)
        hourly=roll.start(available_now=True)
        if hourly is None or not hourly.awaitTermination(180):raise RuntimeError('No hourly query')
        with urllib.request.urlopen('http://127.0.0.1:8050/api/realtime-heatmap',timeout=20) as res:
            api=json.load(res)
        snapshot=read(data/'live_stream_state.json')
        ids=lambda events:{x['canonical_id'] for x in events}
        api_ids=ids(api['events'])
        with urllib.request.urlopen('http://127.0.0.1:8050/api/review-events',timeout=20) as res:
            review=json.load(res)
        pending=ids(review['events'])
        hot=api_ids|pending
        assert not api_ids & pending and len(pending)==api['review_count']
        assert api['served_from']==review['served_from']=='redis'
        assert hot==ids(snapshot['events'])==set(cache.zrange('flood:timeline:zset',0,-1))
        assert api_ids==set(cache.zrange('flood:geo:index',0,-1))
        for group,allowed in [(api,{'confirmed'}),(review,{'suspect','unverified'})]:
            for e in group['events']:
                assert e['veracity']['status']==db[e['id']]['veracity']['status'] in allowed
                for cid in e['report_ids']:
                    assert db[cid.removeprefix('sim_')]['veracity']['status'] in allowed
        members={cid for e in api['events'] for cid in e['report_ids']}
        a1=read(out/'a1.json')
        ref={x['id']:x for x in a1['predictions']}
        details=[]
        for row in rows:
            uid=row['id']
            e=db.get(uid,{})
            loc=e.get('location',{})
            ver=e.get('veracity',{})
            content=ver.get('content_check',{})
            line=dict(id=uid,persisted=bool(e),on_map='sim_'+uid in api_ids,in_alert_cluster='sim_'+uid in members,review_root='sim_'+uid in pending,level=loc.get('precision','unresolved'),
                      street=loc.get('street'),ward=loc.get('ward'),status=ver.get('status','not_served'),
                      model=ver.get('scoring_model'),ai=content.get('source'),branch=content.get('branch'),
                      fallback=content.get('fallback_reason'),weather=(ver.get('weather_check') or {}).get('checked',False))
            if uid in ref:
                line['reference_level']=ref[uid]['level']
                line['gold_level']=row['level']
                if row.get('road') or row.get('valid_roads'):line['road_ok']=geo._road_matches(row,line['street'] or '')
                if row.get('ward'):line['ward_ok']=geo.name_key(line['ward'] or '')==geo.name_key(row['ward'])
            else:line['is_real_flood']=row['is_real_flood']
            details.append(line)
        g=[x for x in details if 'gold_level' in x]
        v=[x for x in details if 'is_real_flood' in x]
        count=lambda key:dict(Counter(str(x[key]) for x in details if x['persisted']))
        def metric(key):
            eligible=[x[key] for x in g if key in x]
            return geo.wilson_ci(sum(eligible),len(eligible))
        result=dict(health=h,scope='simulation, text, synthetic 60s interarrival, v5 cached weather on common keys, historical requests otherwise. Missing location not served; no live crawl',
                    kafka_input=len(events),progress=progress,raw_files=len(list((data/'lakehouse/raw_reports').rglob('*.jsonl'))),
                    normalized_files=len(list((data/'lakehouse/flood_events').rglob('report-*.jsonl'))),delta_rows=len(db),
                    hourly_input=sum(int(b['numInputRows']) for b in hourly.recentProgress),redis_dashboard_events=len(api_ids),
                    dashboard_from=api['served_from'],dashboard_file_redis_ids_equal=True,review_count=len(pending),hot_count=len(hot),elapsed_s=round(time.time()-t0,2),
                    ai=count('ai'),branches=count('branch'),models=count('model'),fallback=count('fallback'),weather=count('weather'),
                    a1=dict(persisted=sum(x['persisted'] for x in g),level=geo.wilson_ci(sum(x['gold_level']==x['level'] for x in g),len(g)),
                            same_level_as_gis=sum(x['reference_level']==x['level'] for x in g),road=metric('road_ok'),ward=metric('ward_ok')),
                    a2=dict(persisted=sum(x['persisted'] for x in v),all_inputs=summarize(v),only_persisted=summarize([x for x in v if x['persisted']])))
        assert sum(hits.values())>=340
        common=sum(e['veracity']['weather_check']==observations.get(k,{}).get('result') for k,e in db.items())
        result['matched_weather']=dict(common=common,checked=sum(hits.values()),unique_keys=len(hits))
        print(result,flush=True)
        save('stream.json',dict(summary=result,rows=details))
    finally:
        server.shutdown()
        server.server_close()
        stream.stop()
        with KafkaAdminClient(bootstrap_servers=broker) as admin:
            admin.delete_topics([topic])
if __name__=='__main__':
    main()
