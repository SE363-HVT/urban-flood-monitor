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
        until=time.monotonic()+25
        while time.monotonic()<until and requests['GET','/sample.mp4']<2:time.sleep(.5)
        sample=dict(scope='local transport/inference only; unrelated dashboard poster + project audio + test caption; no accuracy claim',
            endpoint=r['branch'],latency_ms=r['latency_ms'],transcript_chars=len(r['audio_transcript']),
            visual=r['visual_prediction'],triplets=len(r['aste_triplets']),score=r['content_confidence_score'],
            via_checker={k:chk['content_check'].get(k) for k in ['source','branch','elapsed_ms','timeout_used','fallback_reason']},
            requests={str(k):v for k,v in requests.items()})
        print(sample)
        save('media.json',sample)
    finally:srv.shutdown();srv.server_close()
