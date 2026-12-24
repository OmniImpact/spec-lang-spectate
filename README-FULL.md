# Spectate System Monitor — Full Architecture & Engineering Guide

> Quick overview and commands: [README.md](README.md) · Package index: [src/README.md](src/README.md) · CIMV standard: [ARCHITECTURE-SPEC.md](ARCHITECTURE-SPEC.md) · Code style & SpecDoc: [docs/STYLE-GUIDE.md](docs/STYLE-GUIDE.md)

Spectate (`spec-lang-spectate`) is a pure-Spec native desktop system monitor designed as a reference **CIMV (Coordinator–Interface–Model–View)** application. Every feature—from multi-threaded OS telemetry sampling to reactive vector charts and persisted user preferences—is structured around strict unidirectional ownership, narrow capability interfaces, and zero-logic declarative views.

---

## Table of Contents

1. [CIMV Architecture in Spectate](#1-cimv-architecture-in-spectate)
2. [Runtime Threading & Data Flow](#2-runtime-threading--data-flow)
3. [Feature & Tab Breakdown](#3-feature--tab-breakdown)
4. [Charting & Per-Pixel Line Overlap Blending](#4-charting--per-pixel-line-overlap-blending)
5. [OS / ABI Integration & Platform Support](#5-os--abi-integration--platform-support)
6. [Settings Persistence & Interface Segregation](#6-settings-persistence--interface-segregation)
7. [Headless Testing Strategy](#7-headless-testing-strategy)
8. [Build, Lint, Documentation & CI Pipeline](#8-build-lint-documentation--ci-pipeline)
9. [Complete Package & File Reference](#9-complete-package--file-reference)

---

## 1. CIMV Architecture in Spectate

Spectate strictly follows the two non-negotiable rules of [ARCHITECTURE-SPEC.md](ARCHITECTURE-SPEC.md):

1. **Interface Hoisting over Field Hoisting** — Views never import concrete Coordinators and never accept dozens of loose callbacks/emitters. Each view receives a single narrow `Interface` (`IShellCoordinator`, `IProcessCoordinator`, `IActivityCoordinator`, or `IDiskCoordinator`) that bundles cohesive reactive `base:signal` emitters and first-class intent method references.
2. **Strict Pure-View Contract** — Across all 9 files in [`src/view/`](src/view/README.md):
   - **Zero control flow** (`if`, `unless`, `match`, `while`, `times`, `each`).
   - **Zero mutable domain state** and **zero `SignalBag`s** (subscriptions are owned by `base:stitch` widgets and detached automatically on `dispose()`).
   - **Zero inline logic closures** — every widget event wires directly to a Coordinator method reference (`onClick: proc:pauseSelected`, `onChange: proc:onSearchQueryChange`, `onSelectKey: proc:onGridKeySelect`, `onTabChange: shell:onTabChange`).
   - **Zero file/OS/bundle I/O** and **zero `src/util/` imports** — icon SVGs and OS capabilities are resolved through the Coordinator interfaces.

### Dependency Direction (ARC Cycle-Safe by Construction)

Spec uses deterministic Automatic Reference Counting (`base:sysinternal:Arc`) with no tracing GC. Because ownership is strictly unidirectional (**View → Interface → Coordinator → Model / Port**), Coordinators never hold references to Views; all updates flow outward through `base:signal` emitters (`TextEmitter`, `BoolEmitter`, `IntEmitter`, `FloatEmitter`, `EnumEmitter`, `StringListEmitter`, `ListEmitter`).

```mermaid
flowchart TD
    Main["Main (Composition Root)"]
    AppView["AppView (Root SuitView)"]
    SubViews["Tab & Chrome Views (src/view/)"]
    UiIfaces["UI Contracts (IShellCoordinator, IProcessCoordinator, IActivityCoordinator, IDiskCoordinator)"]
    Coords["Coordinators (Shell, Process, Activity, Disk)"]
    PortIfaces["Outbound Ports (I*Provider, IShellSettingsStore, IActivitySettingsStore)"]
    Models["Pure Models (Snapshots & View Payloads)"]
    Adapters["Concrete Adapters (System*Provider, AppConfigStore)"]

    Main --> AppView
    Main --> Coords
    Main --> Adapters
    AppView --> SubViews
    SubViews --> UiIfaces
    Coords -.-> UiIfaces
    Coords --> Models
    Coords --> PortIfaces
    Adapters -.-> PortIfaces
```

---

## 2. Runtime Threading & Data Flow

To keep UI rendering responsive at all refresh intervals (down to `0.2s`), OS telemetry sampling runs off the UI thread and communicates exclusively via lock-free `SyncQueue` (`>>T<<`) channels:

```mermaid
sequenceDiagram
    participant Timer as Background Timer (Time:setInterval)
    participant Queues as Lock-Free SyncQueues
    participant UI as SuitApp UI Thread (onBeforeRenderUi)
    participant Coord as Coordinators
    participant View as base:stitch / base:wardrobe Views

    Timer->>Queues: Push ProcessSnapshot, DiskSnapshot, CoreCpuSnapshot, MemoryStats, GpuStats, CpuTempC
    Timer->>UI: app:requestUiRedraw()
    UI->>Queues: drainQueues() (keep latest snapshot per channel)
    UI->>Coord: applySnapshot(...)
    Coord->>View: Emit updated values via base:signal Emitters
    View->>UI: Repaint dirty widgets on frame
```

### Lifecycle & Deterministic Teardown (`src/Main.spec`)
- **Timer reconfiguration**: When the user changes the refresh interval (`0.2s`, `0.5s`, `1s`, `2s`, `5s`, `10s`), `ShellCoordinator` updates the atomic `|Int| is currentRateMs` and calls `actCoord:setRefreshMs(ms:)`. On the next `onBeforeRenderUi`, `Main` cancels the previous `Time:setInterval` ID and starts a new interval cleanly.
- **Guaranteed cleanup**: `Defer:push` cancels the active timer, clears `app:onBeforeRenderUi`, and clears `appBag` (`SignalBag`) even on error unwind.

---

## 3. Feature & Tab Breakdown

### Process Tree & Process Grid (`ProcessCoordinator` + `ProcessTreeView` / `ProcessGridView`)
- **Process Tree**: Hierarchical `TreeView` with `autoFitOnResize: true`, column leaders (`Process`, `User`, `Group`, `PID`), and preserved collapse state across live refreshes (`collapsedIds` pruned automatically when PIDs exit).
- **Process Grid**: Sortable `TableView` with numeric sort keys for PID, PPID, CPU%, and Memory, preserving active sort column across refreshes. Rows are subtly tinted using theme tints by `CpuLoadLevel`:
  - `IDLE` (`< 0.1%`): no tint
  - `LOW` (`0.1% – 2%`): neutral tint
  - `MODERATE` (`2% – 20%`): alert tint
  - `HIGH` (`>= 20%`): negative tint
- **Shared Summary & Fuzzy Filter Bar (`ProcessFooterView:summaryBar`)**:
  - User Processes / System Processes scope dropdown.
  - Scope summary (`<count> · <cpu>% CPU · <mem> GB`) intentionally reflects the selected scope (User or System), unaffected by the text search filter.
  - Case-insensitive substring + Levenshtein fuzzy search (`ProcessMatcher`) across process name, PID, and user.
- **OS-Aware Process Action Bar (`ProcessFooterView:actionBar`) & Confirmation Toast (`ProcessConfirmOverlay`)**:
  - Declaratively renders `Pause`, `Resume`, `Interrupt`, `Reload`, `Terminate`, and `Kill` buttons bound to `proc:can*()` capability checks.
  - Clicking an action opens a reactive bottom `Toast` overlay (`ProcessConfirmOverlay`) with extra explicit warning text (`ToastKind:ERROR`) if the selected PID is Spectate itself. Pending confirmations auto-cancel if the target PID exits before confirmation.

### Activity Monitor (`ActivityCoordinator` + `ActivityMonitorView`)
- **CPU (top half)**:
  - Stacked per-core line chart (`StackedLineLayer`) with per-segment threshold gradients (`70%` alert, `90%` negative) and `LineOverlapMode:TINT_BLEND`.
  - Toggleable per-core bar chart (`BarLayer` with `80%` "High" annotation) and toggleable CPU package temperature arc gauge (`ArcGaugeLayer`, `20°C–120°C`, alert at `90°C`, warning at `100°C`, concentric circular `°C`/`°F` toggle button).
- **Memory (lower-upper quarter)**:
  - Stacked GB chart (`Used`, `Buffers`, `Cached`) with color-coded series legend and `LineOverlapMode:BLEND`.
  - Toggleable **Swap** arc gauge (`ArcGaugeLayer`) positioned to the right of the Memory chart, displaying used/total swap as a non-interactive centered fraction (`1.3 GB` over a divider line over `8 GB`) with persisted visibility (`showSwap`).
- **GPU Usage & GPU Memory (bottom quarter, side-by-side)**:
  - Dedicated GPU utilization (%) and VRAM (GB) charts with hardware model and VRAM capacity in titles.
- **Footer & History Window**:
  - Left: host OS name (`HardwareInfo:osName`).
  - Center: configurable history window button (`30s` default, popover accepting `5–3600` seconds) controlling sample capacity `(windowSec * 1000) / refreshMs` clamped to `5..600` samples so memory stays strictly bounded.
  - Right: toggle buttons for per-core bars, CPU temperature gauge, and Swap gauge.

### Disk Status (`DiskCoordinator` + `DiskStatusView`)
- Renders a reactive `base:stitch:ListColumn` of mounted non-pseudo storage partitions (`GroupBox` with mount title, device/filesystem subtitle, capacity progress bar, and usage text).
- Automatically matches each partition's block device (e.g. `/dev/nvme0n1p2` → `nvme0n1`, `/dev/sda1` → `sda`) to live block-device I/O counters and embeds the matched I/O panel (`visible: vol:hasIo`) directly inside the partition card.
- Any active block devices without a matching mounted partition appear in an "Other Devices" `GroupBox` (`visible: disk:hasUnmatchedIo()`).

### System & Network (`SystemNetworkCoordinator` + `SystemNetworkView`)
- **Host Details**: 2-column `GroupBox` displaying Hostname, OS, Kernel, Arch, CPU, GPU, live Uptime, and 1/5/15-minute Load Averages.
- **Network Throughput Chart**: Unstacked multi-series `LineLayer` (`RX` in `ChartColor:PASSIVE`, `TX` in `ChartColor:ALERT`, `LineOverlapMode:BLEND`) with an auto-scaling MB/s Y ceiling and a color-coded `ChartLegend` in the `GroupBox` title bar.
- **Network Interfaces**: Scrollable `ListColumn` of per-interface cards showing link state/speed (`Up · 1000 Mbps`), live RX/TX MB/s, and cumulative GB totals.

### Application Status Bar & Context-Sensitive Shortcuts (`ShellCoordinator` + `StatusBarView` + `AboutDialog`)
- Left: refresh-rate dropdown (`0.2s`–`10s`).
- Center: context-sensitive keyboard shortcut hints (`IShellCoordinator:shortcutHint()`) updating reactively per active tab (`Del`/`Esc` on Process tabs, `Ctrl+B/T/S/W` on Activity Monitor, `Ctrl+1–5` / `Ctrl+D` globally).
- Right: Light/Dark theme toggle button and non-blocking `base:wardrobe:AboutDialog`.

---

## 4. Charting & Per-Pixel Line Overlap Blending

Spectate uses `base:chart` (`Chart`, `GridLayer`, `StackedLineLayer`, `BarLayer`, `ArcGaugeLayer`, `AnnotationLayer`). On multi-core stacked line charts, idle cores sit at nearly identical cumulative Y positions and previously overwrote tinted hot cores underneath.

Spectate enables `base:chart:layer:graph:LineOverlapMode` backed by `base:loom:LoomLineAccum` (64-bit per-pixel accumulator with dirty-rect compositing):
- **`OVERWRITE`** (default): standard painter's order, zero scratch buffer allocated.
- **`BLEND`** (used on Memory): equal-weight per-pixel color average across overlapping strokes.
- **`TINT_BLEND`** (used on CPU): chroma-weighted per-pixel blend (`weight = a * (1 + chroma * 31 / 255)`) so a single saturated alert/warning core shines through clearly even when overlapped by 15+ neutral idle cores, while isolated single lines render at 100% crisp opacity.

---

## 5. OS / ABI Integration & Platform Support

All OS interactions are isolated behind narrow port interfaces in [`src/coordinator/interfaces/`](src/coordinator/interfaces/README.md) with concrete adapters in [`src/util/`](src/util/README.md):

| Telemetry / Control | Port Interface | Concrete Adapter | Underlying Stdlib / OS Backend |
|---|---|---|---|
| Process list, CPU/mem, signals | `IProcessProvider` | `SystemProcessProvider` | `base:sys:Process` (Linux `/proc`, macOS `libproc`/signals, Windows Toolhelp/`NtSuspendProcess`) |
| Partitions & Disk I/O | `IDiskProvider` | `SystemDiskProvider` | `base:sys:Disk` (Linux `/proc/mounts` + `/proc/diskstats`, macOS/Windows best-effort) |
| Per-core CPU ticks | `ICoreCpuProvider` | `SystemCoreCpuReader` | `base:sys:SystemStats:coreCpu()` (Linux `/proc/stat` cols 1..8 via `SystemStatsAbi`) |
| System Memory & Swap | `IMemoryProvider` | `SystemMemoryProvider` | `base:sys:SystemStats:memory()` |
| GPU Usage & VRAM | `IGpuProvider` | `SystemGpuProvider` | `base:sys:SystemStats:gpu()` |
| CPU Package Temp | `ICpuTempProvider` | `SystemCpuTempProvider` | `base:sys:SystemStats:cpuTempC()` |
| Host Vitals & Network | `ISystemNetworkProvider` | `SystemNetworkProvider` | `base:sys:SystemStats:hostStatus()` & `SystemStats:network()` |
| Persisted Settings | `IShellSettingsStore`, `IActivitySettingsStore` | `AppConfigStore` | `base:data:AppConfig` (`spectate/settings.json`) |

---

## 6. Settings Persistence & Interface Segregation

User preferences are split along **Interface Segregation** boundaries:
- [`IShellSettingsStore`](src/coordinator/interfaces/IShellSettingsStore.spec): `theme`, `refreshRateMs`, `selectedTab` → injected only into `ShellCoordinator`.
- [`IActivitySettingsStore`](src/coordinator/interfaces/IActivitySettingsStore.spec): `chartWindowSec`, `showCoreBars`, `showCpuTemp`, `tempUnitF` → injected only into `ActivityCoordinator`.
- [`AppConfigStore`](src/util/AppConfigStore.spec) implements both interfaces via Spec multiple inheritance (`Class of IShellSettingsStore, IActivitySettingsStore is AppConfigStore`) and writes native JSON primitives (`String`, `Int`, `Boolean`).

---

## 7. Headless Testing Strategy

Because every View is pure and every OS dependency sits behind an `Interface`, **100% of application behavior is tested headlessly in [`tests/MainTest.spec`](tests/MainTest.spec)** without creating a window or GPU context:
- 8 in-memory fakes (`FakeSettingsStore`, `FakeDiskProvider`, `FakeCpuTempProvider`, `FakeProcessProvider`, `FakeCoreCpuProvider`, `FakeMemoryProvider`, `FakeGpuProvider`, `FakeSystemNetworkProvider`).
- 21 deterministic headless unit tests (zero live-OS dependencies) covering all 5 tabs, context-sensitive shortcut hints, theme/settings persistence, refresh rate callbacks, process tree hierarchy & self-parent safety, CPU load tint bands, OS action capabilities & confirmation auto-cancel, fuzzy search, User/System filter scoping, Activity Monitor history/core bars/Memory/Swap gauge/GPU/CPU temp, Disk Status grouping & counter-wrap clamping, System & Network host vitals & unstacked RX/TX deltas, and `FormatUtil` edge cases.

Run the suite with:
```bash
../spec-lang/bin/specunit -s ../spec-lang/bin/spec -S src -t tests -g specLangSpectate
```

---

## 8. Build, Lint, Documentation & CI Pipeline

- **Manifest**: [spec-lang-spectate.json](spec-lang-spectate.json) pins the exact `specLangCommit`, declares bundled `resources/` assets, and resolves `../spec-lang` libraries.
- **Linter**: `../spec-lang/bin/speclint -t src -t tests` enforces hard tabs, line/method length limits, Spec idioms, and import hygiene (**0 warnings, 0 notices**).
- **SpecDoc & `spectoolkit`**: Every `.spec` file carries `#!` package headers and `##` doc comments (`@param`, `@return`, `@fallback`), paired with linked `README.md` and `DOCS.md` (`<!-- @before ... -->` / `<!-- @after ... -->`) guides in every package directory.
- **CI / Releases**: Tagged releases (`v##.##.###`) fetch the pinned `specLangCommit`, bootstrap the Spec compiler, run Spectate's `speclint` and `specunit` suites, build release binaries across all target platforms, and publish release artifacts.

---

## 9. Complete Package & File Reference

- [`src/README.md`](src/README.md) · [`src/DOCS.md`](src/DOCS.md) — `Main.spec`
- [`src/coordinator/interfaces/README.md`](src/coordinator/interfaces/README.md) · [`src/coordinator/interfaces/DOCS.md`](src/coordinator/interfaces/DOCS.md) — 4 UI contracts + 8 outbound ports
- [`src/coordinator/README.md`](src/coordinator/README.md) · [`src/coordinator/DOCS.md`](src/coordinator/DOCS.md) — `ShellCoordinator`, `ProcessCoordinator`, `ActivityCoordinator`, `DiskCoordinator`
- [`src/model/README.md`](src/model/README.md) · [`src/model/DOCS.md`](src/model/DOCS.md) — `ProcessSnapshot`, `CoreCpuSnapshot`, `DiskSnapshot`, `DiskVolumeRow`, `DiskIoRow`
- [`src/view/README.md`](src/view/README.md) · [`src/view/DOCS.md`](src/view/DOCS.md) — `AppView`, `StatusBarView`, `IconButton`, `ProcessTreeView`, `ProcessGridView`, `ProcessFooterView`, `ProcessConfirmOverlay`, `ActivityMonitorView`, `DiskStatusView`
- [`src/util/README.md`](src/util/README.md) · [`src/util/DOCS.md`](src/util/DOCS.md) — 7 concrete adapters, 5 helpers, 4 enums
