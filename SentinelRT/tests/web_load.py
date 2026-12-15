import concurrent.futures
import json
import os
import statistics
import time
import urllib.request
import base64

BASE = os.environ.get("TEST_URL", "http://127.0.0.1:10000")
AUTH = base64.b64encode(os.environ.get("TEST_AUTH", "viewer:ci-viewer").encode()).decode()

def request(i):
    path = ("/health", "/data", "/api/history")[i % 3]
    start = time.monotonic()
    req = urllib.request.Request(BASE + path, headers={"Authorization": "Basic " + AUTH})
    with urllib.request.urlopen(req, timeout=10) as response:
        body = response.read()
        assert response.status == 200
        if path != "/health":
            assert isinstance(json.loads(body), list)
    return (time.monotonic() - start) * 1000

if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        values = sorted(pool.map(request, range(120)))
    p95 = values[113]
    print(json.dumps({"requests": len(values), "concurrency": 8, "median_ms": statistics.median(values), "p95_ms": p95, "max_ms": max(values)}))
    assert p95 < 2000, "Load regression exceeded 2s p95"
