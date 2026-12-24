# `specLangSpectate:coordinator:interfaces`

Narrow CIMV capability contracts (inbound View-to-Coordinator interfaces) and outbound I/O ports (Coordinator-to-Adapter interfaces).

> Related guides: [Coordinators (`specLangSpectate:coordinator`)](../README.md) · [Views (`specLangSpectate:view`)](../../view/README.md) · [Utilities & Adapters (`specLangSpectate:util`)](../../util/README.md) · [Symbol Guides (`DOCS.md`)](DOCS.md)

---

## Key Types

### Inbound UI Capability Contracts (Hoisted into Views)
- [`IShellCoordinator`](IShellCoordinator.spec) — Top-level tabs, refresh-rate selector, Light/Dark theme emitters, About dialog toggle, and shell icon SVGs.
- [`IProcessCoordinator`](IProcessCoordinator.spec) — Process Tree roots, Process Grid rows, summary/filter/search emitters, OS action visibility + icons + direct intent methods (`pauseSelected`, `killSelected`, etc.), and confirmation toast state.
- [`IActivityCoordinator`](IActivityCoordinator.spec) — CPU stacked-line and per-core bar series, Memory/GPU/VRAM series, CPU temperature arc gauge emitters, history-window popover controls, and toggle icon SVGs.
- [`IDiskCoordinator`](IDiskCoordinator.spec) — Partition cards with matched I/O (`volumes`), unmatched block-device I/O cards (`unmatchedIo`), visibility flag, and storage summary footer.
- [`ISystemNetworkCoordinator`](ISystemNetworkCoordinator.spec) — Host identity/vitals emitters, unstacked RX/TX network series, auto-scaled Y bound, interface rows, and footer summary.

### Outbound Telemetry & Persistence Ports (Injected into Coordinators)
- [`IShellSettingsStore`](IShellSettingsStore.spec) — Narrow persistence port for shell preferences (theme, refresh rate, selected tab).
- [`IActivitySettingsStore`](IActivitySettingsStore.spec) — Narrow persistence port for Activity Monitor preferences (history window, core bars, CPU temp visibility & unit).
- [`IProcessProvider`](IProcessProvider.spec) — OS process enumeration, per-PID CPU/memory queries, OS action capability checks, signal dispatch, and host identity (`selfPid`, `threadCount`, `currentUser`).
- [`IDiskProvider`](IDiskProvider.spec) — Mounted partition listing and block-device I/O counters.
- [`ICoreCpuProvider`](ICoreCpuProvider.spec) — Per-core cumulative CPU tick sampling.
- [`IMemoryProvider`](IMemoryProvider.spec) — Host RAM counters (`used`, `buffers`, `cached`, `total`).
- [`IGpuProvider`](IGpuProvider.spec) — Host GPU utilization and VRAM counters.
- [`ICpuTempProvider`](ICpuTempProvider.spec) — Host CPU package temperature in degrees Celsius.
- [`ISystemNetworkProvider`](ISystemNetworkProvider.spec) — Host uptime/load averages and non-loopback network interface counters.
