import subprocess,json
rows=[json.loads(x) for x in subprocess.check_output(['build/sentinel-host','320'],text=True).splitlines()]
assert len(rows)==320
assert all(r['stopped'] for r in rows[100:125])
assert rows[154]['stopped']==0
assert rows[250]['missed'] and rows[250]['stopped']
assert rows[250]["watchdog_trips"] >= 1
assert rows[280]['stopped']==0
print('PASS: telemetry, overheating stop, deadline fault, recovery')
