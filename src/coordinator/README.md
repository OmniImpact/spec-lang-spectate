# `specLangSpectate:coordinator`

Application coordinators owning all mutable state, reactive `base:signal` emitters, domain formatting, filtering, and user intent handlers.

> Related guides: [Interfaces (`specLangSpectate:coordinator:interfaces`)](interfaces/README.md) · [Models (`specLangSpectate:model`)](../model/README.md) · [Views (`specLangSpectate:view`)](../view/README.md) · [Utilities (`specLangSpectate:util`)](../util/README.md) · [Symbol Guides (`DOCS.md`)](DOCS.md)

---

## Key Types

- [`ShellCoordinator`](ShellCoordinator.spec) — Implements [`IShellCoordinator`](interfaces/IShellCoordinator.spec). Manages top-level tabs, refresh-rate selection, Light/Dark theme toggling, About dialog visibility, and shell settings persistence via [`IShellSettingsStore`](interfaces/IShellSettingsStore.spec).
- [`ProcessCoordinator`](ProcessCoordinator.spec) — Implements [`IProcessCoordinator`](interfaces/IProcessCoordinator.spec). Computes per-process CPU% deltas, CPU load tint bands, User/System scoping, case-insensitive Levenshtein fuzzy search, tree collapse preservation, and process-control confirmation workflows via [`IProcessProvider`](interfaces/IProcessProvider.spec).
- [`ActivityCoordinator`](ActivityCoordinator.spec) — Implements [`IActivityCoordinator`](interfaces/IActivityCoordinator.spec). Maintains bounded rolling histories (`5..600` samples) for per-core CPU, stacked Memory (GB), GPU utilization, GPU VRAM (GB), and CPU package temperature (°C/°F), persisting preferences via [`IActivitySettingsStore`](interfaces/IActivitySettingsStore.spec).
- [`DiskCoordinator`](DiskCoordinator.spec) — Implements [`IDiskCoordinator`](interfaces/IDiskCoordinator.spec). Groups block-device I/O throughput and busy ratios onto matching mounted partitions, isolates unmatched devices, and computes the storage summary footer via [`IDiskProvider`](interfaces/IDiskProvider.spec).
- [`SystemNetworkCoordinator`](SystemNetworkCoordinator.spec) — Implements [`ISystemNetworkCoordinator`](interfaces/ISystemNetworkCoordinator.spec). Manages host identity, live uptime and load averages, unstacked RX/TX network throughput series, auto-scaled Y bounds, and per-interface cards via [`ISystemNetworkProvider`](interfaces/ISystemNetworkProvider.spec).

---

## Example (Headless Coordinator Testing)

```spec
local FakeProcessProvider is prov: (
	procs: Array([ProcessInfo(pid: 42, ppid: 1, name: 'worker', user: 'alice', group: 'alice')]),
	myPid: 999,
	userName: 'alice'
);
local ProcessCoordinator is proc: (processProvider: prov);
proc:onGridKeySelect(key: '42');
proc:pauseSelected();
# proc:confirmVisible():current() == true
proc:confirmPendingAction();
# prov:lastActionPid == 42
```
