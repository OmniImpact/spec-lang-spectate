# `specLangSpectate:util`

Stateless formatting/matching helpers, domain enums, asset loader, and concrete OS/storage port adapters.

> Related guides: [Root (`specLangSpectate`)](../README.md) · [Interfaces (`specLangSpectate:coordinator:interfaces`)](../coordinator/interfaces/README.md) · [Coordinators (`specLangSpectate:coordinator`)](../coordinator/README.md) · [Models (`specLangSpectate:model`)](../model/README.md) · [Symbol Guides (`DOCS.md`)](DOCS.md)

---

## Key Types

### Concrete Outbound Port Adapters
- [`AppConfigStore`](AppConfigStore.spec) — Implements [`IShellSettingsStore`](../coordinator/interfaces/IShellSettingsStore.spec) and [`IActivitySettingsStore`](../coordinator/interfaces/IActivitySettingsStore.spec) using `base:data:AppConfig` (`settings.json`).
- [`SystemProcessProvider`](SystemProcessProvider.spec) — Implements [`IProcessProvider`](../coordinator/interfaces/IProcessProvider.spec) via `base:sys:Process`.
- [`SystemDiskProvider`](SystemDiskProvider.spec) — Implements [`IDiskProvider`](../coordinator/interfaces/IDiskProvider.spec) via `base:sys:Disk`.
- [`SystemCoreCpuReader`](SystemCoreCpuReader.spec) — Implements [`ICoreCpuProvider`](../coordinator/interfaces/ICoreCpuProvider.spec) via `base:sys:SystemStats:coreCpu()`.
- [`SystemMemoryProvider`](SystemMemoryProvider.spec) — Implements [`IMemoryProvider`](../coordinator/interfaces/IMemoryProvider.spec) via `base:sys:SystemStats`.
- [`SystemGpuProvider`](SystemGpuProvider.spec) — Implements [`IGpuProvider`](../coordinator/interfaces/IGpuProvider.spec) via `base:sys:SystemStats`.
- [`SystemCpuTempProvider`](SystemCpuTempProvider.spec) — Implements [`ICpuTempProvider`](../coordinator/interfaces/ICpuTempProvider.spec) via `base:sys:SystemStats`.
- [`SystemNetworkProvider`](SystemNetworkProvider.spec) — Implements [`ISystemNetworkProvider`](../coordinator/interfaces/ISystemNetworkProvider.spec) via `base:sys:SystemStats:hostStatus()` and `SystemStats:network()`.

### Stateless Helpers & Asset Loading
- [`FormatUtil`](FormatUtil.spec) — Tenths, GiB, KiB/MiB, MB/s throughput formatting and positive integer/PID parsing.
- [`ProcessMatcher`](ProcessMatcher.spec) — Case-insensitive substring and Levenshtein edit-distance fuzzy process matcher.
- [`ProcessTreeBuilder`](ProcessTreeBuilder.spec) — Converts a flat `Array of ProcessInfo` into an expandable `TreeNode` forest preserving collapsed IDs.
- [`ProcessActionMeta`](ProcessActionMeta.spec) — Canonical display order and labels for `ProcessAction` values.
- [`MonitorIcons`](MonitorIcons.spec) — Loads bundled SVG icons from `Bundle` with a local-file fallback.

### Domain Enums
- [`MonitorTab`](MonitorTab.spec) — Top-level tab display titles.
- [`RefreshRate`](RefreshRate.spec) — Supported polling intervals (`200ms` through `10000ms`).
- [`ProcessFilter`](ProcessFilter.spec) — User vs. System process scope filter.
- [`CpuLoadLevel`](CpuLoadLevel.spec) — Discrete CPU load severity bands (`IDLE`, `LOW`, `MODERATE`, `HIGH`).
