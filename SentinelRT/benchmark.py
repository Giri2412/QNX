import json,sys,statistics
rows=[json.loads(l) for l in open(sys.argv[1]) if l.strip()]
for key in ('latency_us','jitter_us'):
 v=sorted(r[key] for r in rows);print(f'{key}: median={statistics.median(v):.2f}, p99={v[int(.99*(len(v)-1))]:.2f}, max={max(v):.2f}')
print('Missed deadlines:',sum(r['missed'] for r in rows),'Watchdog trips:',rows[-1]['watchdog_trips'])
