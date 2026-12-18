import os, json, subprocess, threading, time, sqlite3, hmac, base64
from datetime import datetime, timezone
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HTML = "<!doctype html><html lang=\"en\"><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>SentinelRT Command Center</title><style>body{background:#0b1420;color:#e4edf5;font:15px system-ui;margin:0}main{max-width:1200px;margin:auto;padding:24px}header{border-bottom:1px solid #334155}small{color:#67e8f9}p{color:#a8bacb}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}article{background:#142333;border:1px solid #304357;border-radius:12px;padding:18px;margin:12px 0}strong{display:block;font-size:25px;margin-top:10px}canvas{width:100%;height:180px}button,select{background:#24394d;color:white;border:1px solid #53738e;border-radius:6px;padding:10px;margin:4px}button{cursor:pointer}pre{white-space:pre-wrap;max-height:240px;overflow:auto}.ok{color:#4ade80}.stop{color:#fb7185}a{color:#67e8f9}html[data-theme=\"light\"]{color-scheme:light}html[data-theme=\"light\"] body{background:#edf2f7;color:#17283a}html[data-theme=\"light\"] article{background:#fff;border-color:#cbd5e1}html[data-theme=\"light\"] header{border-color:#cbd5e1}html[data-theme=\"light\"] p{color:#475569}html[data-theme=\"light\"] small,html[data-theme=\"light\"] a{color:#0369a1}html[data-theme=\"light\"] button,html[data-theme=\"light\"] select{background:#fff;color:#17283a;border-color:#94a3b8}html[data-theme=\"light\"] .ok{color:#166534}html[data-theme=\"light\"] .stop{color:#be123c}html[data-theme=\"light\"] canvas{background:#f1f5f9;border-radius:6px}html[data-theme=\"contrast\"] body{background:#000;color:#fff}html[data-theme=\"contrast\"] article{background:#000;border:2px solid #fff}html[data-theme=\"contrast\"] p,html[data-theme=\"contrast\"] small{color:#fff}html[data-theme=\"contrast\"] button,html[data-theme=\"contrast\"] select{background:#000;color:#fff;border:2px solid #fff}button:focus-visible,select:focus-visible,a:focus-visible{outline:3px solid #f59e0b;outline-offset:3px}.theme-control{display:flex;align-items:center;justify-content:flex-end;gap:8px;flex-wrap:wrap} :root{--surface:#111d2e;--edge:#26364b;--muted:#9aadc3;--accent:#38bdf8}body{background:#080f1c}main{max-width:1440px;margin-left:230px;padding:32px}aside{position:fixed;inset:0 auto 0 0;width:230px;box-sizing:border-box;background:#101a29;border-right:1px solid var(--edge);padding:28px 18px;display:flex;flex-direction:column;gap:10px}aside b{font-size:22px;letter-spacing:-1px}aside a{display:block;padding:12px;border-radius:8px;text-decoration:none;color:inherit}aside a:hover{background:#253a50}aside small{margin-top:12px;letter-spacing:2px}header{padding:24px 0;border-bottom:1px solid var(--edge)}h1{font-size:clamp(25px,3vw,40px);letter-spacing:-1.5px;margin:10px 0}h2{font-size:16px;letter-spacing:.1px;margin:0 0 16px}article{background:var(--surface);border-color:var(--edge);margin:0;padding:20px;border-radius:14px}main>article,main>.grid{margin:16px 0}.grid{gap:14px}#metrics{grid-template-columns:repeat(4,minmax(0,1fr))}#metrics article{font-size:12px;color:var(--muted);min-width:0}#metrics strong{font-size:clamp(16px,2vw,26px);overflow-wrap:anywhere;color:inherit}#metrics strong.ok{color:#4ade80}#metrics strong.stop{color:#fb7185}#connection{display:inline-block;border:1px solid var(--edge);border-radius:30px;padding:9px 15px;font-size:12px}button{font-weight:600}#run{background:#0284c7;color:white;border-color:#0284c7}button:hover{filter:brightness(1.15)}pre{background:#080f1c;padding:14px;border-radius:8px;font-size:12px;line-height:1.7}html[data-theme=\"light\"]{--surface:#fff;--edge:#d5deea;--muted:#475569}html[data-theme=\"light\"] aside{background:#fff}html[data-theme=\"light\"] pre{background:#eef2f7}html[data-theme=\"light\"] #metrics strong.ok{color:#166534}html[data-theme=\"light\"] #metrics strong.stop{color:#be123c}html[data-theme=\"contrast\"] aside,html[data-theme=\"contrast\"] pre{background:#000;border:1px solid white}html[data-theme=\"contrast\"]{--muted:#fff;--edge:#fff}section{scroll-margin-top:20px}html{scroll-behavior:smooth}@media(max-width:1000px){#metrics{grid-template-columns:repeat(2,minmax(0,1fr))}main{margin-left:190px;padding:20px}aside{width:190px}}@media(max-width:680px){aside{position:static;width:auto;flex-direction:row;flex-wrap:wrap;padding:12px;align-items:center}aside a{font-size:12px;padding:8px}aside small{display:none}main{margin:0;padding:14px}.theme-control{justify-content:flex-start}article{padding:14px}} aside a[aria-current=\"location\"]{background:#253a50;color:#7dd3fc}html[data-theme=\"light\"] aside a[aria-current=\"location\"]{background:#e0f2fe;color:#075985}button:disabled{opacity:.55;cursor:wait}button,select{min-height:44px}canvas{display:block;max-width:100%}article{min-width:0}pre{overflow-wrap:anywhere}#connection[data-state=\"error\"]{color:#fb7185;border-color:#fb7185}#connection[data-state=\"live\"]{color:#4ade80}html[data-theme=\"light\"] #connection[data-state=\"live\"]{color:#166534}html[data-theme=\"light\"] #connection[data-state=\"error\"]{color:#be123c}.skip{position:absolute;left:12px;top:-100px;z-index:10;background:#fff;color:#000;padding:12px}.skip:focus{top:12px}.toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:8px}.environment{font-size:12px;letter-spacing:.08em;text-transform:uppercase}footer{border-top:1px solid var(--edge);padding:20px 0;color:var(--muted);font-size:12px}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}@media(max-width:420px){#metrics{grid-template-columns:1fr 1fr}#metrics article{padding:10px}main{padding:10px}canvas{height:140px}}</style><a class=\"skip\" href=\"#overview\">Skip to dashboard</a><aside aria-label=\"Dashboard navigation\"><b>◈ SentinelRT</b><small>WORKSPACE</small><a href=\"#overview\">Overview</a><a href=\"#telemetry\">Live telemetry</a><a href=\"#incidents\">Safety incidents</a><a href=\"#lab\">Scenario laboratory</a><a href=\"#archive\">Test reports</a><small>RESOURCES</small><a href=\"https://github.com/Giri2412/QNX\">Documentation ↗</a></aside><main id=\"overview\" tabindex=\"-1\"><header><div class=\"theme-control\"><label for=\"theme\">Appearance</label><select id=\"theme\"><option value=\"system\">System default</option><option value=\"dark\">Dark</option><option value=\"light\">Light</option><option value=\"contrast\">High contrast</option></select></div><small class=\"environment\">SENTINELRT / SAFETY OPERATIONS / SIMULATION</small><h1>Robotic safety command center</h1><p>Linux simulation · adaptive statistical anomaly detection · no physical control or native QNX execution</p></header><p id=\"connection\" role=\"status\">Connecting…</p><div class=\"grid\" id=\"metrics\"></div><article><h2>Monitoring controls</h2><div class=\"toolbar\"><button id=\"estop\" style=\"background:#991b1b;border-color:#ef4444\">EMERGENCY STOP</button><button id=\"reset\">Manual reset</button><button id=\"pause\" aria-pressed=\"false\">Pause view</button><button id=\"download\">Export CSV</button><select id=\"window\" aria-label=\"Chart history\"><option value=\"100\">100 samples</option><option value=\"300\" selected>300 samples</option><option value=\"600\">600 samples</option></select></div><p id=\"estopstatus\" role=\"status\">Emergency-stop latch: clear. Simulation only; no physical equipment is controlled.</p><p>Automatic fault scenarios: sensor overheating at cycles 100–124; deadline stall at cycle 250. Recovery requires 30 healthy samples.</p></article><div class=\"grid\" id=\"telemetry\"><article><h2>Latency · µs</h2><canvas role=\"img\" aria-label=\"Execution latency history; deadline 10000 microseconds\" id=\"latency\" width=\"600\" height=\"180\"></canvas><small>Red: 10,000 µs deadline</small></article><article><h2>Sensor signal</h2><canvas role=\"img\" aria-label=\"Sensor signal history; upper limit 80\" id=\"sensor\" width=\"600\" height=\"180\"></canvas><small>Red: upper limit 80</small></article><article><h2>Anomaly score</h2><canvas role=\"img\" aria-label=\"Anomaly score history; threshold 6\" id=\"anomaly\" width=\"600\" height=\"180\"></canvas><small>Red: threshold 6</small></article></div><article id=\"incidents\"><h2>Safety incident history · current run</h2><pre id=\"events\">Waiting…</pre></article><a href=\"https://github.com/Giri2412/QNX\">Source and QNX instructions</a><article id=\"lab\"><h2>Native simulation test bench</h2><p>Run an isolated C-engine scenario and inspect actual measured results. No physical hardware is controlled.</p><select id=\"scenario\" aria-label=\"Fault scenario\"><option value=\"normal\">Nominal operation</option><option value=\"heat\">Sensor overheating</option><option value=\"stall\">Deadline stall</option><option value=\"combined\">Combined faults</option></select><button id=\"run\">Execute test</button><p id=\"teststatus\" role=\"status\">Ready</p><div class=\"grid\" id=\"testmetrics\"></div><pre id=\"testevents\"></pre></article><article id=\"archive\"><h2>Historical test reports</h2><button id=\"history\">Refresh reports</button><pre id=\"reports\">No reports loaded</pre></article><footer>SentinelRT · Engineering simulation · Not certified for physical safety control.</footer></main><script>\nconst $=id=>document.getElementById(id);let data=[],paused=false,busy=false;function chart(id,key,limit){const c=$(id).getContext('2d'),w=600,h=180,s=data.slice(-Number($('window').value)),m=Math.max(limit*1.15,...s.map(x=>Number(x[key])||0));c.clearRect(0,0,w,h);c.strokeStyle='#fb7185';c.beginPath();c.moveTo(0,h-limit/m*h);c.lineTo(w,h-limit/m*h);c.stroke();c.strokeStyle=document.documentElement.dataset.theme==='light'?'#0369a1':'#67e8f9';c.lineWidth=2;c.beginPath();s.forEach((x,i)=>{const px=i*w/Math.max(1,s.length-1),y=h-Number(x[key])/m*h;i?c.lineTo(px,y):c.moveTo(px,y)});c.stroke()}\nfunction render(){if(!data.length)return;const a=data.at(-1),l=data.map(x=>x.latency_us).sort((a,b)=>a-b),p99=l[Math.ceil(l.length*.99)-1];const metrics=[['Safety state',a.stopped?'PROTECTIVE STOP':'NOMINAL',a.stopped?'stop':'ok'],['Cycle',a.cycle],['Latency',a.latency_us.toFixed(1)+' µs'],['P99 latency',p99.toFixed(1)+' µs'],['Jitter',a.jitter_us.toFixed(1)+' µs'],['Anomaly score',a.z.toFixed(2)],['Deadline misses',data.filter(x=>x.missed).length],['Watchdog trips',a.watchdog_trips]];$('metrics').replaceChildren(...metrics.map(([k,v,cls])=>{const el=document.createElement('article'),b=document.createElement('strong');el.textContent=k;b.textContent=v;b.className=cls||'';el.append(b);return el}));chart('latency','latency_us',10000);chart('sensor','sensor',80);chart('anomaly','z',6);$('events').textContent=data.filter(x=>x.transition||x.missed).map(x=>'Cycle '+x.cycle+' | '+(x.transition?(x.stopped?'STOP':'RECOVER'):'DEADLINE MISS')+' | '+x.latency_us+' µs').join('\\n')||'No incidents in current run';}\nasync function refresh(){if(paused||busy)return;busy=true;try{const r=await fetch('/data',{cache:'no-store'});if(!r.ok)throw Error();data=await r.json();$('connection').dataset.state='live';$('connection').textContent='Connected · '+data.length+' samples in current run';render()}catch{$('connection').dataset.state='error';$('connection').textContent='Connection unavailable · retrying'}finally{busy=false}}$('estop').onclick=async()=>{if(!confirm('Latch the simulated emergency stop? No physical equipment will be controlled.'))return;try{const r=await fetch('/api/emergency-stop',{method:'POST'}),d=await r.json();if(!r.ok)throw Error(d.error);$('estopstatus').textContent='EMERGENCY STOP LATCHED · manual reset required';await refresh()}catch(e){$('estopstatus').textContent='Stop command failed: '+e.message}};$('reset').onclick=async()=>{if(!confirm('Request manual reset of the simulated emergency-stop latch?'))return;try{const r=await fetch('/api/reset',{method:'POST'}),d=await r.json();if(!r.ok)throw Error(d.error);$('estopstatus').textContent=d.message;await refresh()}catch(e){$('estopstatus').textContent='Reset rejected: '+e.message}};async function refreshEStop(){try{const r=await fetch('/api/status');const d=await r.json();$('estopstatus').textContent=d.emergency_stop_latched?'EMERGENCY STOP LATCHED · manual reset required':'Emergency-stop latch: clear · '+d.samples+' live samples'}catch{}}$('pause').onclick=()=>{paused=!paused;$('pause').setAttribute('aria-pressed',String(paused));$('pause').textContent=paused?'Resume view':'Pause view';if(paused)$('connection').textContent='View paused · simulation continues';else refresh()};$('window').onchange=render;$('download').onclick=()=>{if(!data.length)return;const keys=Object.keys(data[0]),csv=[keys.join(','),...data.map(x=>keys.map(k=>x[k]).join(','))].join('\\n'),url=URL.createObjectURL(new Blob([csv],{type:'text/csv'})),a=document.createElement('a');a.href=url;a.download='sentinelrt-telemetry.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};refresh();setInterval(refresh,750);setInterval(refreshEStop,1500);\n$('run').onclick=async()=>{const b=$('run');b.disabled=true;$('teststatus').textContent='Executing native Linux C engine…';$('testmetrics').replaceChildren();$('testevents').textContent='';try{const r=await fetch('/api/scenario',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({scenario:$('scenario').value})}),d=await r.json();if(!r.ok)throw Error(d.error);$('teststatus').textContent='Execution completed · '+d.scenario;for(const [k,v] of Object.entries(d.metrics)){const a=document.createElement('article'),s=document.createElement('strong');a.textContent=k;s.textContent=v;a.append(s);$('testmetrics').append(a)}$('testevents').textContent=d.events.map(x=>'Cycle '+x.cycle+' | '+(x.stopped?'STOP':'RECOVER')+' | '+x.latency_us+' µs').join('\\n')||'No state transitions'}catch(e){$('teststatus').textContent='Test unavailable: '+e.message}finally{b.disabled=false}};$('history').onclick=async()=>{try{const r=await fetch('/api/history');if(!r.ok)throw Error();const d=await r.json();$('reports').textContent=d.map(x=>x.created+' | '+x.scenario+' | '+JSON.stringify(x.metrics)).join('\\n')||'No completed tests'}catch{$('reports').textContent='History unavailable'}};const media=matchMedia('(prefers-color-scheme: dark)');function applyTheme(){const v=$('theme').value;document.documentElement.dataset.theme=v==='system'?(media.matches?'dark':'light'):v;try{localStorage.setItem('sentinel-theme',v)}catch{}if(data.length)render()}try{const saved=localStorage.getItem('sentinel-theme');if(['system','dark','light','contrast'].includes(saved))$('theme').value=saved}catch{}$('theme').onchange=applyTheme;media.addEventListener('change',()=>{if($('theme').value==='system')applyTheme()});applyTheme();const nav=[...document.querySelectorAll('aside a[href^=\"#\"]')];function navState(){const target=location.hash||'#overview';nav.forEach(a=>{if(a.getAttribute('href')===target)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')})}addEventListener('hashchange',navState);navState();$('history').click();</script></html>"
rows = deque(maxlen=1200)
lock = threading.Lock()
last_sample = 0.0
estop_latched = False
operator_events = deque(maxlen=200)
def record_operator_event(action):
    event = {"time": datetime.now(timezone.utc).isoformat(), "action": action}
    operator_events.appendleft(event)
    try:
        with sqlite3.connect(DB) as db:
            db.execute("INSERT INTO operator_events(created,action) VALUES(?,?)", (event["time"], action))
    except sqlite3.Error:
        pass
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
                            row["estop_latched"] = estop_latched
                            if estop_latched:
                                row["stopped"] = 1
                                row["fault"] = 1
                            rows.append(row)
                            last_sample = time.monotonic()
                    except (ValueError, KeyError):
                        continue
        except OSError as exc:
            print(exc, flush=True)
        time.sleep(1)

scenario_slot = threading.BoundedSemaphore(1)
DB = os.environ.get("SENTINEL_DB", "sentinel.db")
def init_db():
    with sqlite3.connect(DB) as db:
        db.execute("CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY, created TEXT, scenario TEXT, payload TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS operator_events (id INTEGER PRIMARY KEY, created TEXT, action TEXT)")
def save_report(scenario, payload):
    with sqlite3.connect(DB) as db:
        db.execute("INSERT INTO reports(created,scenario,payload) VALUES(?,?,?)", (datetime.now(timezone.utc).isoformat(),scenario,json.dumps(payload)))
        db.execute("DELETE FROM reports WHERE id NOT IN (SELECT id FROM reports ORDER BY id DESC LIMIT 500)")
def restore_operator_state():
    global estop_latched
    with sqlite3.connect(DB) as db:
        row = db.execute("SELECT action FROM operator_events ORDER BY id DESC LIMIT 1").fetchone()
    estop_latched = bool(row and row[0] == "EMERGENCY_STOP_LATCHED")
rate_lock = threading.Lock()
last_request = 0.0
class Handler(BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        super().end_headers()

    def authorized(self, operator=False):
        secret = os.environ.get("SENTINEL_OPERATOR_PASSWORD")
        viewer = os.environ.get("SENTINEL_VIEWER_PASSWORD")
        if not secret and not viewer:
            return True
        header = self.headers.get("Authorization", "")
        for name, password in (("operator",secret),("viewer",viewer)):
            if password and (not operator or name == "operator"):
                expected = "Basic " + base64.b64encode((name+":"+password).encode()).decode()
                if hmac.compare_digest(header.encode(),expected.encode()):
                    return True
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="SentinelRT"')
        self.end_headers()
        return False

    def json_response(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        global last_request
        if not self.authorized(operator=True):
            return
        global estop_latched
        if self.path == "/api/emergency-stop":
            with lock:
                estop_latched = True
                if rows:
                    latest = dict(rows[-1])
                    latest.update({"stopped": 1, "fault": 1, "transition": 1, "estop_latched": True})
                    rows.append(latest)
            record_operator_event("EMERGENCY_STOP_LATCHED")
            return self.json_response(200, {"status": "STOPPED", "latched": True, "message": "Simulated emergency stop latched. No physical equipment is controlled."})
        if self.path == "/api/reset":
            with lock:
                if not estop_latched:
                    return self.json_response(409, {"error": "No operator emergency stop is latched"})
                estop_latched = False
                if rows:
                    latest = dict(rows[-1])
                    latest.update({"estop_latched": False, "transition": True})
                    rows.append(latest)
            record_operator_event("MANUAL_RESET")
            return self.json_response(200, {"status": "RESET_REQUESTED", "latched": False, "message": "Operator latch cleared. The underlying simulator may still report a protective stop."})
        if self.path != "/api/scenario":
            return self.json_response(404, {"error": "Not found"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 256:
                raise ValueError()
            self.connection.settimeout(5)
            scenario = json.loads(self.rfile.read(size))["scenario"]
            if scenario not in ("normal", "heat", "stall", "combined"):
                raise ValueError()
        except (ValueError, KeyError, TypeError, OSError):
            return self.json_response(400, {"error": "Invalid scenario request"})
        with rate_lock:
            if time.monotonic() - last_request < 5:
                return self.json_response(429, {"error": "Rate limit; retry in five seconds"})
            last_request = time.monotonic()
        if not scenario_slot.acquire(blocking=False):
            return self.json_response(429, {"error": "Test bench busy; retry shortly"})
        try:
            p = subprocess.run(["./build/sentinel-host", "320", scenario], capture_output=True, text=True, timeout=12, check=True)
            samples = [json.loads(line) for line in p.stdout.splitlines()]
            if len(samples) != 320:
                raise ValueError("Incomplete telemetry")
            latencies = sorted(x["latency_us"] for x in samples)
            metrics = {"Samples": len(samples), "P99 latency (us)": round(latencies[316], 2), "Deadline misses": sum(x["missed"] for x in samples), "Watchdog trips": samples[-1]["watchdog_trips"], "Protective stops": sum(x["transition"] and x["stopped"] for x in samples), "Final state": "STOP" if samples[-1]["stopped"] else "NOMINAL"}
            payload = {"scenario": scenario, "metrics": metrics, "events": [x for x in samples if x["transition"]], "telemetry": samples}
            save_report(scenario, payload)
            self.json_response(200, payload)
        except (subprocess.SubprocessError, OSError, ValueError, KeyError, sqlite3.Error):
            self.json_response(503, {"error": "Simulation execution failed"})
        finally:
            scenario_slot.release()

    def do_GET(self):
        if self.path != "/health" and not self.authorized():
            return
        if self.path == "/api/history":
            with sqlite3.connect(DB) as db:
                result = [{"created": t, "scenario": s, "metrics": json.loads(p)["metrics"]} for t,s,p in db.execute("SELECT created,scenario,payload FROM reports ORDER BY id DESC LIMIT 50")]
            return self.json_response(200,result)
        if self.path == "/api/operator-events":
            with sqlite3.connect(DB) as db:
                result = [{"time": t, "action": a} for t,a in db.execute("SELECT created,action FROM operator_events ORDER BY id DESC LIMIT 100")]
            return self.json_response(200,result)
        if self.path == "/api/status":
            with lock:
                return self.json_response(200, {"emergency_stop_latched": estop_latched, "samples": len(rows), "last_sample_age_seconds": round(time.monotonic()-last_sample, 3) if last_sample else None})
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
    init_db()
    restore_operator_state()
    threading.Thread(target=simulate, daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "10000"))), Handler).serve_forever()
