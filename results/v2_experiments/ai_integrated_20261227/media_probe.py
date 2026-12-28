"""Exercise the real slow endpoint with existing local CPU fixtures, not a labeled video."""
from replay_ai import health, save, url, ev
import json, threading, urllib.request, time
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from collections import Counter

audio=Path('data/audio_sample/sample_0.mp4').read_bytes()
poster=Path('documents/se363_final_report/figures/fig_se363_06_dashboard_ui.png').read_bytes()
requests=Counter()
class Fixture(BaseHTTPRequestHandler):
    def do_HEAD(self):self.send_file(False)
    def do_GET(self):self.send_file(True)
    def send_file(self,body):
        requests[(self.command,self.path)]+=1
        site='http://127.0.0.1:'+str(self.server.server_port)
        html=f'''<!doctype html><html><head><title>Local RadiNet sample</title>
        <meta property="og:image" content="{site}/poster.png">
        <meta property="og:video" content="{site}/sample.mp4">
        <meta property="og:video:type" content="video/mp4"></head>
        <body><video controls poster="{site}/poster.png"><source src="{site}/sample.mp4" type="video/mp4"></video></body></html>'''
        routes={'/sample.mp4':('video/mp4',audio),'/poster.png':('image/png',poster),'/index.html':('text/html',html.encode())}
        if self.path not in routes:return self.send_error(404)
        mime,data=routes[self.path]
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        if body:self.wfile.write(data)
if __name__=='__main__':
    health()
    srv=ThreadingHTTPServer(('127.0.0.1',0),Fixture)
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    media='http://127.0.0.1:'+str(srv.server_port)+'/index.html'
    text='Mưa lớn ngập sâu trên đường Tô Ngọc Vân, Thủ Đức, nhiều xe chết máy.'
    payload=dict(post_id='fixture_01',text=text,video_url=media,media_urls=[media])
    try:
        with urllib.request.urlopen(urllib.request.Request(url,json.dumps(payload).encode(),headers={'Content-Type':'application/json'}),timeout=120) as resp:
            r=json.load(resp)
        print(r['branch'],r['latency_ms'],len(r['audio_transcript']),r['visual_prediction'],len(r['aste_triplets']),requests,flush=True)
        checker=ev.vc_mod.VeracityChecker()
        chk=checker.verify_event(dict(payload,id='fixture_02'))['veracity']
        import tempfile, os
        from bigdata.streaming import spark_flood_processor as sf
        from bigdata.streaming.media_enrichment import MediaEnrichment
        from pipeline.spatio_temporal_clusterer import SpatioTemporalClusterer
        from unittest.mock import patch
        p=sf.SparkFloodProcessor.__new__(sf.SparkFloodProcessor)
        p.mode="live"
        p.veracity_checker=checker
        p.media=MediaEnrichment(checker)
        p.clusterer=SpatioTemporalClusterer()
        p.recent_reports={}
        p.active_events_cache=[]
        p.redis_client=None
        with tempfile.TemporaryDirectory(dir=os.environ['RN_WORK']) as temp, patch.object(sf,"STREAM_STATE_FILE",str(Path(temp)/'state.json')), patch.object(sf,'LAKEHOUSE_DIR',str(Path(temp)/'events')),patch.object(sf,'REDIS_AVAILABLE',False):
            start=time.monotonic()
            report=checker.verify_event(dict(payload,id="fixture_03",canonical_id="fixture_03",report_version="v3",create_time=int(time.time())),defer_media=True)
            p._publish_verified_batch([report],1)
            first=time.monotonic()-start
            get=lambda:json.loads(Path(sf.STREAM_STATE_FILE).read_bytes())['events'][0]
            initial=get()
            assert initial['media_enrichment']['state']=='pending' and initial['veracity']['content_check']['branch']=='fast_path'
            while time.monotonic()-start<40 and p.media.pending:
                time.sleep(.1)
                p._recover_hot_snapshot()
            last=get()
            elapsed=time.monotonic()-start
            p.media.close()
            evidence=last['media_enrichment']
            assert evidence['state']=='completed' and evidence['result']['audio_transcript']
            assert json.loads(p._media_path(report).read_bytes())==evidence
            assert last['veracity']==initial['veracity']
            metrics=dict(first_snapshot_s=round(first,3),final_snapshot_s=round(elapsed,3),status=last['veracity']['status'],
                         primary_unchanged=True,state=evidence['state'],transcript_chars=len(evidence['result']['audio_transcript']))
        sample=dict(scope='local transport/inference only; unrelated dashboard poster + project audio + test caption; no accuracy claim',
            async_stream=metrics,endpoint=r['branch'],latency_ms=r['latency_ms'],transcript_chars=len(r['audio_transcript']),
            visual=r['visual_prediction'],triplets=len(r['aste_triplets']),score=r['content_confidence_score'],
            via_checker={k:chk['content_check'].get(k) for k in ['source','branch','elapsed_ms','timeout_used','fallback_reason']},
            requests={str(k):v for k,v in requests.items()})
        print(sample)
        save('media.json',sample)
    finally:srv.shutdown();srv.server_close()
