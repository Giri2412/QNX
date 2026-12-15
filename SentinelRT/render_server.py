import os, json, subprocess, threading, time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HTML = "<!doctype html><meta charset=utf-8><title>SentinelRT</title><style>body{background:#101923;color:#e2e8f0;font:16px system-ui;margin:5%;}article{background:#1e303b;padding:20px;border-radius:12px;margin:12px 0}canvas{width:100%;height:220px}b{color:#38bdf8}pre{white-space:pre-wrap}</style><h1>SentinelRT | Linux simulation dashboard</h1><p>Live simulated telemetry on Linux; not native QNX or physical equipment.</p><article id=\"status\">Waiting for telemetry</article><article>Deadline latency (microseconds)<canvas id=\"chart\" width=\"900\" height=\"220\"></canvas></article><article><h2>State transitions</h2><pre id=\"events\"></pre></article><script>async function refresh(){try{let r=await fetch('/data'),d=await r.json();if(!d.length)return;let a=d.at(-1);statusEl.textContent=`Cycle ${a.cycle} | ${a.stopped?'PROTECTIVE STOP':'NOMINAL'} | Sensor ${a.sensor} | Latency ${a.latency_us} us | Watchdog trips ${a.watchdog_trips} | Missed deadlines ${d.filter(x=>x.missed).length}`;let c=chart.getContext('2d');c.clearRect(0,0,900,220);let s=d.slice(-300),m=Math.max(10000,...s.map(x=>x.latency_us));c.strokeStyle='#f87171';c.beginPath();c.moveTo(0,220-10000/m*210);c.lineTo(900,220-10000/m*210);c.stroke();c.strokeStyle='#38bdf8';c.beginPath();s.forEach((x,i)=>{let y=220-x.latency_us/m*210;i?c.lineTo(i*900/Math.max(1,s.length-1),y):c.moveTo(0,y)});c.stroke();events.textContent=d.filter(x=>x.transition).map(x=>`Cycle ${x.cycle}: ${x.stopped?'STOP':'RECOVER'} | latency ${x.latency_us} us`).join('\\\\n')}catch(e){statusEl.textContent='Waiting for readable telemetry'}}let statusEl=document.getElementById('status');refresh();setInterval(refresh,250)</script>"
rows = deque(maxlen=1200)
lock = threading.Lock()
def simulate():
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
                    except (ValueError, KeyError):
                        continue
        except OSError as exc:
            print(exc, flush=True)
        time.sleep(1)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            with lock:
                healthy = bool(rows)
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
