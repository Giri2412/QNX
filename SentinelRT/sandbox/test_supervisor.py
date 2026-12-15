import subprocess,sys
base=[sys.executable,'sandbox/supervisor.py','--cycles','320']
r=subprocess.run(base,capture_output=True,text=True);assert r.returncode==0,r.stderr
r=subprocess.run(base+['--kill-at','20'],capture_output=True,text=True);assert r.returncode==3 and 'SUPERVISOR_STOP' in r.stderr,r.stderr
r=subprocess.run(base+['--timeout-ms','25'],capture_output=True,text=True);assert r.returncode==3 and 'heartbeat_timeout' in r.stderr,r.stderr
print('PASS: normal completion, worker death, heartbeat timeout')
