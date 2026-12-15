#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
make test
python3 sandbox/test_supervisor.py
mkdir -p results
python3 sandbox/supervisor.py > results/telemetry.jsonl
python3 benchmark.py results/telemetry.jsonl
