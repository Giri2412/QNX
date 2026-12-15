"""Independent host process supervisor; simulated interlock, not hardware safety."""
import argparse,json,subprocess,selectors,time,sys
p=argparse.ArgumentParser();p.add_argument('--cycles',type=int,default=320);p.add_argument('--timeout-ms',type=float,default=100);p.add_argument('--kill-at',type=int,default=-1);p.add_argument('--binary',default='build/sentinel-host');a=p.parse_args()
child=subprocess.Popen([a.binary,str(a.cycles)],stdout=subprocess.PIPE,bufsize=0)
s=selectors.DefaultSelector();s.register(child.stdout,selectors.EVENT_READ);last=time.monotonic();buf=b'';count=0
try:
 while True:
  events=s.select(.005)
  if events:
   chunk=child.stdout.read(65536)
   if not chunk: break
   buf+=chunk
   while b'\n' in buf:
    line,buf=buf.split(b'\n',1);row=json.loads(line);last=time.monotonic();count+=1;print(json.dumps(row),flush=True)
    if row['cycle']==a.kill_at: child.kill()
  if time.monotonic()-last>a.timeout_ms/1000:
   print(json.dumps({'event':'SUPERVISOR_STOP','reason':'heartbeat_timeout','samples':count}),file=sys.stderr);sys.exit(3)
 rc=child.wait()
 if rc or count!=a.cycles:
  print(json.dumps({'event':'SUPERVISOR_STOP','reason':'worker_exit','samples':count}),file=sys.stderr);sys.exit(3)
finally:
 if child.poll() is None: child.kill()
 child.wait();s.close()
