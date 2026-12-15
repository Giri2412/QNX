# Codelab: Detect a stalled control loop on QNX 8.0
1. Obtain QNX SDP 8.0 and boot the official x86-64 QEMU target following the vendor quick start.
2. Source the installed SDP environment and run `make qnx` on the development host.
3. Transfer build/sentinel-qnx using the target's configured transfer method. On target run `uname -a`, then `chmod +x sentinel-qnx` and `./sentinel-qnx 600 > telemetry.jsonl`.
4. Observe stderr for native safety pulses and scheduling status. Copy telemetry to the host.
5. Run `python3 benchmark.py telemetry.jsonl` and `python3 dashboard.py telemetry.jsonl`; open localhost:8080.
6. Inspect cycles 100–124 (overheating), 250 (35 ms stall), and subsequent recovery. Compare watchdog trips and deadline misses. Report actual results, not expected numbers.
7. Experiment with the watchdog timeout and control period in src/main.c, rebuild and compare. Do not connect real actuators.
