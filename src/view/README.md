# `specLangSpectate:view`

100% pure declarative CIMV views built on `base:suit`, `base:stitch`, `base:wardrobe`, and `base:chart`.

> Related guides: [Root (`specLangSpectate`)](../README.md) · [Interfaces (`specLangSpectate:coordinator:interfaces`)](../coordinator/interfaces/README.md) · [Coordinators (`specLangSpectate:coordinator`)](../coordinator/README.md) · [Models (`specLangSpectate:model`)](../model/README.md) · [Symbol Guides (`DOCS.md`)](DOCS.md)

---

## Pure-View Invariants

Every class in `specLangSpectate:view` strictly upholds `ARCHITECTURE-SPEC.md` §4:
- **Zero control flow**: no `if`, `unless`, `match`, `while`, `times`, or `each`.
- **Zero state or signal subscriptions**: no mutable state fields, no `SignalBag`, no inline logic closures.
- **Zero I/O or utility imports**: views depend **only** on narrow `I*Coordinator` interfaces (and `model` row DTOs for `ListColumn`), binding widget properties directly to `Emitter`s and first-class coordinator method references.

---

## Key Types

### Application Shell & Shared Chrome
- [`AppView`](AppView.spec) — Root `SuitView` composing the `TabContainer`, `StatusBarView`, `AboutDialog`, and root `Tooltip` overlay.
- [`StatusBarView`](StatusBarView.spec) — Shared bottom application bar (refresh-rate selector, Light/Dark theme toggle, About button).
- [`IconButton`](IconButton.spec) — Reusable compact tintable SVG + label button helper supporting static or reactive `visible`.

### Process Tabs & Overlays
- [`ProcessTreeView`](ProcessTreeView.spec) — Process Tree tab (`TreeView` with `autoFitOnResize`, confirmation overlay, and shared footers).
- [`ProcessGridView`](ProcessGridView.spec) — Process Grid tab (`TableView` with numeric sort keys, CPU load tinting, confirmation overlay, and shared footers).
- [`ProcessFooterView`](ProcessFooterView.spec) — Shared summary/filter/fuzzy-search bar and centered OS-aware process action bar.
- [`ProcessConfirmOverlay`](ProcessConfirmOverlay.spec) — Bottom-aligned reactive confirmation `Toast` overlay for process-control actions.

### Telemetry & Storage Tabs
- [`ActivityMonitorView`](ActivityMonitorView.spec) — Activity Monitor tab: stacked per-core CPU chart (`LineOverlapMode:TINT_BLEND`), toggleable per-core bar chart, CPU package temperature arc gauge, stacked Memory chart (`LineOverlapMode:BLEND`) with toggleable Swap fraction arc gauge, side-by-side GPU Usage + GPU Memory charts, and history-window popover.
- [`DiskStatusView`](DiskStatusView.spec) — Disk Status tab: reactive `ListColumn` of partition `GroupBox`es (with embedded matched I/O panels), unmatched "Other Devices" `GroupBox`, and summary footer.
- [`SystemNetworkView`](SystemNetworkView.spec) — System & Network tab: Host Details `GroupBox`, unstacked RX/TX network chart (`LineLayer` with `BLEND` and `ChartLegend`), reactive `ListColumn` of interface cards, and footer summary.
