# `specLangSpectate` Symbol Guides

Detailed lifecycle and threading notes for the Spectate composition root.

<!-- @before specLangSpectate:Main -->
`Main` is the **only** class in Spectate that knows about concrete OS adapters (`System*Provider`, `AppConfigStore`), concrete Coordinators (`ShellCoordinator`, `ProcessCoordinator`, `DiskCoordinator`, `ActivityCoordinator`), and the root View (`AppView`) simultaneously. All other layers communicate strictly through narrow `Interface` contracts.
<!-- @after specLangSpectate:Main -->
### Threading & Queue Architecture
1. **Background timer thread (`Time:setInterval` in `ThreadScope`)**: Samples OS process, disk, per-core CPU, memory, GPU, and CPU temperature telemetry off the UI thread and pushes plain value snapshots into lock-free `>>T<<` queues (`SyncQueue`).
2. **UI render thread (`app:onBeforeRenderUi`)**: Restarts the interval timer when the user changes refresh rate, drains only the latest snapshot from each queue, and applies snapshots to the Coordinators, which emit reactive updates to `base:stitch` / `base:wardrobe` widgets.
3. **Deterministic cleanup (`Defer:push`)**: Cancels the active interval timer, clears `app:onBeforeRenderUi`, and clears `appBag` even on early exit or error unwind.
<!-- @end -->
