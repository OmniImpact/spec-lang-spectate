# Spectate System Monitor

**Spectate** (`spec-lang-spectate`) is a native desktop system monitor written 100% in **Spec** using `base:suit`, `base:stitch`, `base:wardrobe`, and `base:chart`. It serves both as a fast, lightweight cross-platform system monitor and as a **reference implementation of pure CIMV (Coordinator–Interface–Model–View) architecture** in Spec.

For the full deep-dive (threading model, reactive data flow, charting & overlap blending, OS/ABI telemetry, settings persistence, and CI release pipeline), see **[README-FULL.md](README-FULL.md)**.

---

## Screenshots

Generated headlessly in pure Spec via `base:suit:SuitSnapshot` and `base:fabric:PngCodec` using mocked telemetry in [tools/GenScreenshots.spec](tools/GenScreenshots.spec).

| Activity Monitor (Dark) | Activity Monitor (Light) | Disk Status |
| :---: | :---: | :---: |
| ![Activity Monitor Dark](docs/images/activity-dark.png) | ![Activity Monitor Light](docs/images/activity-light.png) | ![Disk Status](docs/images/disk-dark.png) |

| System & Network | Process Tree | Process Grid |
| :---: | :---: | :---: |
| ![System & Network](docs/images/network-dark.png) | ![Process Tree](docs/images/process-tree-dark.png) | ![Process Grid](docs/images/process-grid-dark.png) |

---

## Highlights

- **Process Tree & Process Grid** — Live parent/child process hierarchy (`autoFitOnResize`) and sortable process table with numeric sort keys, CPU load tint bands (`0.1–2%`, `2–20%`, `20%+`), User/System scope filtering, case-insensitive Levenshtein fuzzy search, and OS-aware process controls (`Pause`, `Resume`, `Interrupt`, `Reload`, `Terminate`, `Kill`) with self-target protection.
- **Activity Monitor** — Real-time stacked per-core CPU chart (backed by `SystemStats:coreCpu()` ABI with chroma-weighted `TINT_BLEND` overlap compositing), toggleable per-core bar chart, CPU package temperature arc gauge (`°C`/`°F`), stacked Memory chart (Used / Buffers / Cached in GB) with a toggleable Swap fraction arc gauge (`used / total`), side-by-side GPU Usage + GPU Memory charts, and a configurable rolling history window (`5s–3600s`).
- **Disk Status** — Mounted partition capacity cards with matched block-device I/O throughput, IOPS, and busy ratios grouped inline, plus unmatched devices and a storage summary footer.
- **System & Network** — Host identity and live vitals (Hostname, OS, Kernel, Arch, CPU, GPU, Uptime, Load Averages), unstacked RX/TX network throughput chart (`LineLayer` with `BLEND` overlap compositing and color-coded legend), and live network interface cards.
- **Context-Sensitive Keyboard Shortcuts** — Centered in the bottom status bar and driven reactively by `IShellCoordinator:shortcutHint()`.
- **Pure CIMV Architecture** — Every View in [`src/view/`](src/view/README.md) is 100% pure declarative Spec: zero `if`/`match`/loops, zero `SignalBag`s, zero inline logic closures, zero file/OS I/O, and zero concrete coordinator imports.

---

## Architecture Overview (Pure CIMV)

Spectate enforces strict unidirectional ownership (**View → Interface → Coordinator → Model / Port**), guaranteeing ARC cycle-safety by construction and 100% headless unit testability.

```mermaid
flowchart LR
    subgraph Composition["Composition Root (src/Main.spec)"]
        Main["Main (SuitApp + Time:setInterval + SyncQueues)"]
    end

    subgraph Views["Pure Declarative Views (src/view/)"]
        AppView["AppView (SuitView)"]
        TabViews["ProcessTreeView / ProcessGridView / ActivityMonitorView / DiskStatusView / SystemNetworkView / StatusBarView"]
    end

    subgraph Interfaces["Narrow Contracts (src/coordinator/interfaces/)"]
        CoordIfaces["IShellCoordinator / IProcessCoordinator / IActivityCoordinator / IDiskCoordinator / ISystemNetworkCoordinator"]
        Ports["IProcessProvider / IDiskProvider / ICoreCpuProvider / IMemoryProvider / IGpuProvider / ICpuTempProvider / ISystemNetworkProvider / IShellSettingsStore / IActivitySettingsStore"]
    end

    subgraph Coordinators["Coordinators (src/coordinator/)"]
        Coords["ShellCoordinator / ProcessCoordinator / ActivityCoordinator / DiskCoordinator / SystemNetworkCoordinator"]
    end

    subgraph Models["Pure Models (src/model/)"]
        ModelTypes["ProcessSnapshot / CoreCpuSnapshot / DiskSnapshot / NetworkSnapshot / DiskVolumeRow / DiskIoRow / NetInterfaceRow"]
    end

    subgraph Adapters["OS & Storage Adapters (src/util/)"]
        SysAdapters["SystemProcessProvider / SystemDiskProvider / SystemCoreCpuReader / SystemMemoryProvider / SystemGpuProvider / SystemCpuTempProvider / SystemNetworkProvider / AppConfigStore"]
    end

    Main -->|"wires"| AppView
    Main -->|"wires & drains queues"| Coords
    Main -->|"instantiates"| SysAdapters
    AppView --> TabViews
    TabViews -->|"binds emitters & method refs"| CoordIfaces
    Coords -.->|"implements"| CoordIfaces
    Coords -->|"produces / consumes"| ModelTypes
    Coords -->|"queries & persists via"| Ports
    SysAdapters -.->|"implements"| Ports
```

---

## Quick Start

Spectate develops directly against a sibling [`spec-lang`](../spec-lang) checkout (the pinned commit is tracked in `specLangCommit` inside [spec-lang-spectate.json](spec-lang-spectate.json)):

```text
Projects/
├── spec-lang/
└── spec-lang-spectate/
```

Run from the root of `spec-lang-spectate`:

```bash
# Build
../spec-lang/bin/specbuild -c spec-lang-spectate.json build

# Build and run
../spec-lang/bin/specbuild -c spec-lang-spectate.json run

# Run headless unit tests (21 tests)
../spec-lang/bin/specunit -s ../spec-lang/bin/spec -S src -t tests -g specLangSpectate

# Lint all source and test files (0 warnings, 0 notices)
../spec-lang/bin/speclint -t src -t tests

# Regenerate mocked README screenshots (requires no display server)
../spec-lang/bin/spec -i tools/GenScreenshots.spec -s src -s tools \
  --lib-dir ../spec-lang/stdlib/src --lib-dir ../spec-lang/compiler/src --lib-dir ../spec-lang/tooling/src \
  -o /tmp/gen-shots && /tmp/gen-shots
```

---

## Documentation Map

- **[README-FULL.md](README-FULL.md)** — Complete architecture, threading, charting, OS/ABI, and CI guide
- **[src/README.md](src/README.md)** ([`DOCS.md`](src/DOCS.md)) — Root package & composition root (`Main.spec`)
- **[src/coordinator/interfaces/README.md](src/coordinator/interfaces/README.md)** ([`DOCS.md`](src/coordinator/interfaces/DOCS.md)) — Inbound UI contracts & outbound I/O ports
- **[src/coordinator/README.md](src/coordinator/README.md)** ([`DOCS.md`](src/coordinator/DOCS.md)) — Application coordinators & reactive state
- **[src/model/README.md](src/model/README.md)** ([`DOCS.md`](src/model/DOCS.md)) — Thread-safe snapshots & view payloads
- **[src/view/README.md](src/view/README.md)** ([`DOCS.md`](src/view/DOCS.md)) — Pure declarative CIMV views
- **[src/util/README.md](src/util/README.md)** ([`DOCS.md`](src/util/DOCS.md)) — Helpers, enums, and concrete OS/JSON adapters
- **[ARCHITECTURE-SPEC.md](ARCHITECTURE-SPEC.md)** — Official Spec CIMV architecture standard
- **[docs/STYLE-GUIDE.md](docs/STYLE-GUIDE.md)** — Spec code style and SpecDoc standard

---

## License

See [LICENSE](LICENSE).
