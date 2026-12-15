import json,sys,statistics
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
path=Path(sys.argv[1] if len(sys.argv)>1 else 'telemetry.jsonl')
HTML='''<!doctype html><meta charset=utf-8><title>SentinelRT</title><style>body{background:#101923;color:#e2e8f0;font:16px system-ui;margin:5%;}article{background:#1e303b;padding:20px;border-radius:12px;margin:12px 0}canvas{width:100%;height:220px}b{color:#38bdf8}pre{white-space:pre-wrap}</style><h1>SentinelRT | Safety supervisor</h1><article id="status">Waiting for telemetry</article><article>Deadline latency (microseconds)<canvas id="chart" width="900" height="220"></canvas></article><article><h2>State transitions</h2><pre id="events"></pre></article><script>async function refresh(){try{let r=await fetch('/data'),d=await r.json();if(!d.length)return;let a=d.at(-1);statusEl.textContent=`Cycle ${a.cycle} | ${a.stopped?'PROTECTIVE STOP':'NOMINAL'} | Sensor ${a.sensor} | Latency ${a.latency_us} us | Watchdog trips ${a.watchdog_trips} | Missed deadlines ${d.filter(x=>x.missed).length}`;let c=chart.getContext('2d');c.clearRect(0,0,900,220);let s=d.slice(-300),m=Math.max(10000,...s.map(x=>x.latency_us));c.strokeStyle='#f87171';c.beginPath();c.moveTo(0,220-10000/m*210);c.lineTo(900,220-10000/m*210);c.stroke();c.strokeStyle='#38bdf8';c.beginPath();s.forEach((x,i)=>{let y=220-x.latency_us/m*210;i?c.lineTo(i*900/Math.max(1,s.length-1),y):c.moveTo(0,y)});c.stroke();events.textContent=d.filter(x=>x.transition).map(x=>`Cycle ${x.cycle}: ${x.stopped?'STOP':'RECOVER'} | latency ${x.latency_us} us`).join('\\n')}catch(e){statusEl.textContent='Waiting for readable telemetry'}}let statusEl=document.getElementById('status');refresh();setInterval(refresh,250)</script>'''
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path=='/data':
   rows=[]
   if path.exists():
    for line in path.read_text().splitlines():
     try: rows.append(json.loads(line))
     except ValueError: pass
   data=json.dumps(rows).encode();mime='application/json'
  else: data=HTML.encode();mime='text/html'
  self.send_response(200);self.send_header('Content-Type',mime);self.end_headers();self.wfile.write(data)
HTTPServer(('127.0.0.1',int(sys.argv[2]) if len(sys.argv)>2 else 8080),Handler).serve_forever()
