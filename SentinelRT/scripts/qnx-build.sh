#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
: "${QNX_HOST:?Source the QNX SDP 8.0 environment first (QNX_HOST missing)}"
: "${QNX_TARGET:?Source the QNX SDP 8.0 environment first (QNX_TARGET missing)}"
command -v qcc >/dev/null 2>&1 || { echo "qcc not found; install/activate QNX SDP 8.0" >&2; exit 2; }
qcc -Vgcc_ntox86_64 -std=c11 -O2 -Wall -Wextra src/main.c -pthread -lm -o build/sentinel-qnx
qcc -Vgcc_ntox86_64 -std=c11 -O2 -Wall -Wextra src/supervisor.c -o build/supervisor-qnx
{
  echo "QNX native build evidence"
  date -u
  uname -a
  printf 'QNX_HOST=%s\nQNX_TARGET=%s\n' "$QNX_HOST" "$QNX_TARGET"
  qcc -V
  file build/sentinel-qnx build/supervisor-qnx 2>/dev/null || true
} > build/qnx-build-evidence.txt
echo "QNX binaries built. Native target execution still requires a booted QNX 8.0 x86-64 target."
if [ -n "${SENTINEL_QNX_TARGET:-}" ]; then
  command -v scp >/dev/null 2>&1
  command -v ssh >/dev/null 2>&1
  target="${SENTINEL_QNX_USER:-root}@${SENTINEL_QNX_TARGET}"
  scp build/sentinel-qnx build/supervisor-qnx "$target:/tmp/"
  ssh "$target" 'chmod +x /tmp/sentinel-qnx /tmp/supervisor-qnx && /tmp/supervisor-qnx /tmp/sentinel-qnx 320' > build/qnx-native-telemetry.jsonl 2> build/qnx-native-stderr.txt
  echo "Native QNX target execution passed; telemetry saved to build/qnx-native-telemetry.jsonl"
fi
