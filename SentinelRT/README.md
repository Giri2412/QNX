# SentinelRT
Experimental robotic safety-supervisor simulator for QNX SDP 8.0. Not certified, not for controlling physical equipment. The adaptive statistical detector is not a trained AI model. The stop state is simulated; automatic recovery is only for this simulation.

## Host smoke test (Linux)
Run `make test`. Run `./build/sentinel-host 1200 > telemetry.jsonl` and in another terminal `python3 dashboard.py`. Open http://127.0.0.1:8080. Requires C compiler and Python 3.

## QNX 8.0 target (x86-64 QEMU)
Install QNX SDP 8.0 and obtain a bootable QNX 8.0 x86-64 QEMU target using the official QNX Everywhere quick start. Source the SDP environment script for your installation. Run `make qnx`. Transfer build/sentinel-qnx to the target using the transfer method enabled in your QNX image (e.g. SSH if configured). Run `chmod +x sentinel-qnx; ./sentinel-qnx 1200 > telemetry.jsonl` on target. Copy telemetry.jsonl back to host and run dashboard.py. For live display, stream target stdout over an enabled SSH connection into the host telemetry file. Record the target OS version (`uname -a`), compiler output, and actual execution for submission.

## Operator emergency stop (simulation only)
The Render dashboard includes an operator-only emergency-stop latch and manual reset. The API is protected by the operator Basic Auth role:
- `POST /api/emergency-stop` latches the simulated stop.
- `POST /api/reset` clears only the operator latch; the underlying simulation may still be in a protective stop.
- `GET /api/status` reports the latch state.
- `GET /api/operator-events` returns persisted stop/reset audit events.
Viewer credentials cannot invoke stop or reset. This is a software demonstration only and does not actuate or interlock physical equipment.

## QNX evidence
src/main.c uses native ChannelCreate, ConnectAttach, MsgSendPulse and MsgReceivePulse for state-transition notification, guarded by __QNXNTO__. Makefile uses qcc x86-64 target. Pulse send/receive uses a dedicated receiver thread in the same process, not process-level safety isolation. Absolute monotonic timing measures wake-up plus processing latency, not physical actuator response. The watchdog attempts FIFO priority scheduling and reports fallback if unavailable. Host test does not validate QNX APIs or timing guarantees. QNX build and run remain unverified until SDK and target are available.

## Fault scenario
10 ms nominal cycle; simulated overheating at cycles 100–124; injected 35 ms stall at cycle 250; recovery after 30 healthy samples. A separate watchdog thread checks heartbeat age every 1 ms and trips the simulated stop after 20 ms of silence. Telemetry is emitted when the control loop resumes. A production system would require process or hardware isolation and actuator interlock, manual reset and safety validation.

## Benchmark and submission
Run `python3 benchmark.py telemetry.jsonl` for measured latency and jitter. See docs/CODELAB.md and docs/SUBMISSION.md.

## V3 isolated host sandbox
Run `sh sandbox/run.sh` on Linux, or build the optional container with `docker build -t sentinelrt .` and run `docker run --rm --network none sentinelrt`. Docker recipe is provided but not tested here. The Python supervisor runs outside the C worker process, monitors telemetry silence and abnormal exit, terminates a stalled worker and emits a simulated stop event to stderr. This is host-side process isolation, not a native QNX interlock. Run `python3 sandbox/supervisor.py --kill-at 20` to demonstrate worker death (expected exit 3). Run `python3 sandbox/supervisor.py --timeout-ms 25` to demonstrate timeout (expected exit 3). Default timeout is 100 ms. See docs/SANDBOX-RESULTS.txt for actual Linux results.

## V4 native process supervisor
Run `make native-host` and `./build/supervisor-host ./build/sentinel-host 320`.
Inject a worker kill with an additional argument `10`; expected exit status is 3.
On a licensed QNX SDP 8.0 host, source the SDK environment and run `make native-qnx`. Transfer both QNX binaries to the x86-64 target and run `./supervisor-qnx ./sentinel-qnx 320`. Capture stdout and stderr as evidence. QNX build and execution have not been verified. To build on a licensed Linux host with QNX SDP 8.0 sourced, run `sh scripts/qnx-build.sh`. Set `SENTINEL_QNX_TARGET` (and optionally `SENTINEL_QNX_USER`) to copy the binaries to a reachable booted QNX x86-64 target and execute the native supervisor. The optional GitHub Actions workflow requires a self-hosted runner labelled `qnx-sdp-8`; configure `SENTINEL_QNX_TARGET` and `SENTINEL_QNX_USER` repository secrets for target execution. QNX build and execution remain unverified until this licensed environment and target are available. The supervisor signals a simulated stop, not a physical interlock. Its heartbeat depends on worker stdout; it is not a hard-real-time safety guarantee.
