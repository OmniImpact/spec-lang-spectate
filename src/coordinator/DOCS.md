# `specLangSpectate:coordinator` Symbol Guides

Behavioral notes, invariants, and examples for Spectate's four CIMV Coordinators.

<!-- @before specLangSpectate:coordinator:ShellCoordinator -->
`ShellCoordinator` isolates application chrome state (tabs, refresh interval, theme, About dialog) from telemetry domains. It persists user changes immediately through [IShellSettingsStore] and notifies the composition root of refresh-rate changes via `onRefreshMsChanged`.
<!-- @after specLangSpectate:coordinator:ShellCoordinator -->
```spec
local ShellCoordinator is shell: (store: settingsStore);
shell:onTabChange(idx: 2); # Switches to Activity Monitor and persists selectedTab
shell:toggleTheme();       # Flips Light <-> Dark and persists theme
```
<!-- @end -->

<!-- @before specLangSpectate:coordinator:ProcessCoordinator:applySnapshot -->
Computes per-PID CPU% deltas against the previous monotonic timestamp, updates the unfiltered scope summary (`<count> · <cpu>% CPU · <mem> GB`), applies the active User/System filter and fuzzy search query, and publishes fresh `TreeNode` roots and `TableRow` rows while preserving collapsed tree branches and auto-canceling pending confirmations if the target PID exited.
<!-- @end -->

<!-- @before specLangSpectate:coordinator:ActivityCoordinator:applySnapshot -->
Computes per-core `(total - idle) / total` deltas from consecutive `CoreCpuSnapshot` samples, appends to bounded per-core ring histories sized to `(windowSec * 1000) / refreshMs` (clamped to `5..600` samples), and emits immutable `ChartSeries` snapshots so `StackedLineLayer` and `BarLayer` stay memory-bounded.
<!-- @end -->

<!-- @before specLangSpectate:coordinator:DiskCoordinator:applySnapshot -->
Matches each mounted partition device path (e.g. `/dev/nvme0n1p2` → `nvme0n1`, `/dev/sda1` → `sda`) against block-device I/O counters, computes read/write MB/s, IOPS, and busy ratios over the elapsed monotonic interval, emits `DiskVolumeRow` cards with embedded I/O, and routes any remaining block devices into `unmatchedIo`.
<!-- @end -->
