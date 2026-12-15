# SentinelRT — submission draft
Category: Robotics & Medical
Pitch: A real-time robotic safety supervisor prototype that detects stalled control loops and anomalous sensor readings, records timing evidence and demonstrates simulated protective recovery.
QNX evidence: src/main.c contains ChannelCreate, ConnectAttach, MsgSendPulse and MsgReceivePulse; Makefile targets qcc x86-64. Native IPC uses separate threads within one process. QNX execution is not yet verified. Host tests are not evidence of QNX timing guarantees.
## Demo storyboard (2:45)
- 0:00–0:20: Problem and simulated robot safety.
- 0:20–0:45: Show actual QNX target OS and compilation, once verified.
- 0:45–1:30: Show overheating, stalled control loop, watchdog trips and recovery.
- 1:30–2:05: Explain watchdog thread, native pulse receiver and scheduling status.
- 2:05–2:30: Show measured benchmark and dashboard.
- 2:30–2:45: Explain limitations and future process isolation.
Publish real recording publicly on YouTube. Add public repository and tutorial URLs to Devpost. Do not claim certification, physical actuator control or unmeasured timing.
