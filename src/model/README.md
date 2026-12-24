# `specLangSpectate:model`

Pure value models for cross-thread telemetry snapshots and pre-formatted reactive view-row payloads.

> Related guides: [Root (`specLangSpectate`)](../README.md) · [Coordinators (`specLangSpectate:coordinator`)](../coordinator/README.md) · [Views (`specLangSpectate:view`)](../view/README.md) · [Utilities (`specLangSpectate:util`)](../util/README.md) · [Symbol Guides (`DOCS.md`)](DOCS.md)

---

## Key Types

### Cross-Thread Telemetry Snapshots
- [`ProcessSnapshot`](ProcessSnapshot.spec) — Running process list paired with parallel per-PID CPU (μs), resident memory (KiB), and monotonic timestamp.
- [`CoreCpuSnapshot`](CoreCpuSnapshot.spec) — Per-core cumulative `(total, idle)` CPU tick arrays and monotonic timestamp.
- [`DiskSnapshot`](DiskSnapshot.spec) — Mounted filesystem partitions, cumulative block-device I/O counters, and monotonic timestamp.
- [`NetworkSnapshot`](NetworkSnapshot.spec) — Live host status (uptime/load averages), non-loopback network interface counters, and monotonic timestamp.

### Pre-Formatted View Payloads
- [`DiskVolumeRow`](DiskVolumeRow.spec) — Immutable partition card payload (mount title, device/fs subtitle, capacity progress ratio, plus optional matched block-device I/O metrics).
- [`DiskIoRow`](DiskIoRow.spec) — Immutable unmatched block-device I/O card payload (device heading, read/write MB/s + IOPS, totals, and busy ratio).
- [`NetInterfaceRow`](NetInterfaceRow.spec) — Immutable network interface card payload (name, link status/speed, live RX/TX rates, and cumulative totals).
