import os, json, subprocess, threading, time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HTML = "<!doctype html><html lang=\"en\"><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>SentinelRT Command Center</title><style>body{background:#0b1420;color:#e4edf5;font:15px system-ui;margin:0}main{max-width:1200px;margin:auto;padding:24px}header{border-bottom:1px solid #334155}small{color:#67e8f9}p{color:#a8bacb}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}article{background:#142333;border:1px solid #304357;border-radius:12px;padding:18px;margin:12px 0}strong{display:block;font-size:25px;margin-top:10px}canvas{width:100%;height:180px}button,select{background:#24394d;color:white;border:1px solid #53738e;border-radius:6px;padding:10px;margin:4px}button{cursor:pointer}pre{white-space:pre-wrap;max-height:240px;overflow:auto}.ok{color:#4ade80}.stop{color:#fb7185}a{color:#67e8f9}</style><main><header><small>SENTINELRT / SAFETY OPERATIONS</small><h1>Robotic safety command center</h1><p>Linux simulation · adaptive statistical anomaly detection · no physical control or native QNX execution</p></header><p id=\"connection\" role=\"status\">Connecting…</p><div class=\"grid\" id=\"metrics\"></div><article><h2>Monitoring controls</h2><button id=\"pause\">Pause view</button><button id=\"download\">Export CSV</button><select id=\"window\" aria-label=\"Chart history\"><option value=\"100\">100 samples</option><option value=\"300\" selected>300 samples</option><option value=\"600\">600 samples</option></select><p>Automatic fault scenarios: sensor overheating at cycles 100–124; deadline stall at cycle 250. Recovery requires 30 healthy samples.</p></article><div class=\"grid\"><article><h2>Latency · µs</h2><canvas id=\"latency\" width=\"600\" height=\"180\"></canvas><small>Red: 10,000 µs deadline</small></article><article><h2>Sensor signal</h2><canvas id=\"sensor\" width=\"600\" height=\"180\"></canvas><small>Red: upper limit 80</small></article><article><h2>Anomaly score</h2><canvas id=\"anomaly\" width=\"600\" height=\"180\"></canvas><small>Red: threshold 6</small></article></div><article><h2>Safety incident history · current run</h2><pre id=\"events\">Waiting…</pre></article><a href=\"https://github.com/Giri2412/QNX\">Source and QNX instructions</a><article><h2>Interactive safety scenario lab</h2><p>Independent browser demonstration of safety rules. These controls do not modify the C engine or operate hardware.</p><div><button data-case=\"normal\">Normal operation</button><button data-case=\"heat\">Overheating</button><button data-case=\"stall\">Deadline stall</button><button data-case=\"heartbeat\">Heartbeat loss</button><button data-case=\"stop\">Emergency stop</button><button data-case=\"recover\">Recover / reset</button></div><div class=\"grid\"><article>Lab state<strong id=\"labstate\">NOMINAL</strong></article><article>Healthy samples<strong id=\"labcount\">0 / 30</strong></article><article>Scenario<strong id=\"labcase\">Normal</strong></article></div><progress id=\"labprogress\" max=\"30\" value=\"0\" style=\"width:100%\"></progress><pre id=\"lablog\" aria-live=\"polite\">Scenario lab ready.</pre></article></main><script>\nconst $=id=>document.getElementById(id);let data=[],paused=false,busy=false;function chart(id,key,limit){const c=$(id).getContext('2d'),w=600,h=180,s=data.slice(-Number($('window').value)),m=Math.max(limit*1.15,...s.map(x=>Number(x[key])||0));c.clearRect(0,0,w,h);c.strokeStyle='#fb7185';c.beginPath();c.moveTo(0,h-limit/m*h);c.lineTo(w,h-limit/m*h);c.stroke();c.strokeStyle='#67e8f9';c.lineWidth=2;c.beginPath();s.forEach((x,i)=>{const px=i*w/Math.max(1,s.length-1),y=h-Number(x[key])/m*h;i?c.lineTo(px,y):c.moveTo(px,y)});c.stroke()}\nfunction render(){if(!data.length)return;const a=data.at(-1),l=data.map(x=>x.latency_us).sort((a,b)=>a-b),p99=l[Math.ceil(l.length*.99)-1];const metrics=[['Safety state',a.stopped?'PROTECTIVE STOP':'NOMINAL',a.stopped?'stop':'ok'],['Cycle',a.cycle],['Latency',a.latency_us.toFixed(1)+' µs'],['P99 latency',p99.toFixed(1)+' µs'],['Jitter',a.jitter_us.toFixed(1)+' µs'],['Anomaly score',a.z.toFixed(2)],['Deadline misses',data.filter(x=>x.missed).length],['Watchdog trips',a.watchdog_trips]];$('metrics').replaceChildren(...metrics.map(([k,v,cls])=>{const el=document.createElement('article'),b=document.createElement('strong');el.textContent=k;b.textContent=v;b.className=cls||'';el.append(b);return el}));chart('latency','latency_us',10000);chart('sensor','sensor',80);chart('anomaly','z',6);$('events').textContent=data.filter(x=>x.transition||x.missed).map(x=>'Cycle '+x.cycle+' | '+(x.transition?(x.stopped?'STOP':'RECOVER'):'DEADLINE MISS')+' | '+x.latency_us+' µs').join('\\n')||'No incidents in current run';}\nasync function refresh(){if(paused||busy)return;busy=true;try{const r=await fetch('/data',{cache:'no-store'});if(!r.ok)throw Error();data=await r.json();$('connection').textContent='Connected · '+data.length+' samples in current run';render()}catch{$('connection').textContent='Connection unavailable · retrying'}finally{busy=false}}$('pause').onclick=()=>{paused=!paused;$('pause').textContent=paused?'Resume view':'Pause view';if(paused)$('connection').textContent='View paused · simulation continues';else refresh()};$('window').onchange=render;$('download').onclick=()=>{if(!data.length)return;const keys=Object.keys(data[0]),csv=[keys.join(','),...data.map(x=>keys.map(k=>x[k]).join(','))].join('\\n'),url=URL.createObjectURL(new Blob([csv],{type:'text/csv'})),a=document.createElement('a');a.href=url;a.download='sentinelrt-telemetry.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};refresh();setInterval(refresh,750);\nlet labTimer=null,labStopped=false,labCount=0,manual=false;const labEvents=[];function labLog(s){labEvents.unshift(new Date().toLocaleTimeString()+' | '+s);$('lablog').textContent=labEvents.slice(0,20).join('\\n')}function labRender(){const el=$('labstate');el.textContent=labStopped?'PROTECTIVE STOP':'NOMINAL';el.className=labStopped?'stop':'ok';$('labcount').textContent=labCount+' / 30';$('labprogress').value=labCount}document.querySelectorAll('[data-case]').forEach(btn=>btn.onclick=()=>{clearInterval(labTimer);labTimer=null;const k=btn.dataset.case;const names={normal:'Normal operation',heat:'Sensor 95 > 80',stall:'35 ms stall > 10 ms',heartbeat:'Heartbeat silence > 20 ms',stop:'Manual emergency stop',recover:'Healthy sample recovery'};$('labcase').textContent=names[k];if(k==='recover'||k==='normal'){if(manual&&k!=='recover'){labLog('Manual stop latched: explicit reset required');return}manual=false;if(!labStopped){labLog('System already nominal');return}labCount=0;labLog('Recovery started (visual demonstration)');labTimer=setInterval(()=>{labCount++;if(labCount>=30){clearInterval(labTimer);labTimer=null;labStopped=false;labLog('30 healthy samples: nominal state restored')}labRender()},100)}else{labStopped=true;labCount=0;manual=k==='stop'||manual;labLog(names[k]+' → protective stop')}labRender()});labRender();</script></html>"
rows = deque(maxlen=1200)
lock = threading.Lock()
last_sample = 0.0
def simulate():
    global last_sample
    while True:
        try:
            with subprocess.Popen(["./build/sentinel-host", "600"], stdout=subprocess.PIPE, text=True) as proc:
                for line in proc.stdout:
                    try:
                        row = json.loads(line)
                        with lock:
                            if row["cycle"] == 0:
                                rows.clear()
                            rows.append(row)
                            last_sample = time.monotonic()
                    except (ValueError, KeyError):
                        continue
        except OSError as exc:
            print(exc, flush=True)
        time.sleep(1)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            with lock:
                healthy = bool(rows) and time.monotonic() - last_sample < 10
            self.send_response(200 if healthy else 503)
            body = b"ok" if healthy else b"waiting"
            mime = "text/plain"
        elif self.path == "/data":
            with lock:
                body = json.dumps(list(rows)).encode()
            self.send_response(200)
            mime = "application/json"
        elif self.path == "/":
            self.send_response(200)
            body = HTML.encode()
            mime = "text/html; charset=utf-8"
        else:
            self.send_error(404)
            return
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    threading.Thread(target=simulate, daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "10000"))), Handler).serve_forever()
