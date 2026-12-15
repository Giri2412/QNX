# SentinelRT — QNX Global Hackathon

Experimental real-time robotic safety supervisor targeting QNX SDP 8.0. Includes adaptive statistical anomaly detection, watchdog monitoring, simulated fault recovery, process supervision and a telemetry dashboard.

## Quick start (Linux)

```sh
cd SentinelRT
sh sandbox/run.sh
```

## QNX 8.0 (x86-64 QEMU)

Install QNX SDP 8.0 and source its environment script, then run:

```sh
cd SentinelRT
make native-qnx
```

Transfer the binaries to a QNX 8.0 x86-64 target and follow the [full build and run instructions](SentinelRT/README.md).

## Documentation

- [Full project documentation](SentinelRT/README.md)
- [Codelab](SentinelRT/docs/CODELAB.md)
- [Validation report](SentinelRT/docs/V4-VALIDATION.md)
- [Source code](SentinelRT/src)
- [Dashboard screenshot](SentinelRT/results/dashboard.png)

## Validation and limitations

Linux tests are documented in the validation report. Native QNX compilation and execution and Docker execution remain unverified. This is a simulation, not certified safety-critical software; the anomaly detector is statistical, not a trained AI model.

## License

[MIT](LICENSE).
