# `specLangSpectate:view` Symbol Guides

Declarative composition patterns used across Spectate's pure CIMV views.

<!-- @before specLangSpectate:view:AppView -->
`AppView` receives the four narrow coordinator interfaces (`IShellCoordinator`, `IProcessCoordinator`, `IDiskCoordinator`, `IActivityCoordinator`) and hoists each interface only to the sub-views that need it. It wraps the entire window body in a `ZStack` with a single root `Tooltip` overlay so truncated `GroupBox` titles and icon buttons display tooltips cleanly across all tabs.
<!-- @end -->

<!-- @before specLangSpectate:view:ProcessFooterView -->
`ProcessFooterView:actionBar` demonstrates zero-loop, zero-closure OS capability wiring: each of the six process-control buttons binds `visible: proc:canPause()` (etc.), `svg: proc:pauseIcon()`, and `onClick: proc:pauseSelected` directly to `IProcessCoordinator`, so unsupported actions on Windows/macOS/Linux hide declaratively with zero view branching.
<!-- @end -->

<!-- @before specLangSpectate:view:ActivityMonitorView -->
`ActivityMonitorView` wires `StackedLineLayer` with `LineOverlapMode:TINT_BLEND` on the CPU chart (so saturated alert/warning core strokes remain visible even when overlapped by many idle neutral cores) and `LineOverlapMode:BLEND` on the Memory chart.
<!-- @end -->

<!-- @before specLangSpectate:view:DiskStatusView -->
`DiskStatusView` uses `base:stitch:ListColumn` for both partition cards and unmatched I/O cards, binding `visible: vol:hasIo` on each partition's nested I/O `Panel` so the entire tab renders with zero `if` statements and zero manual `SignalBag` subscriptions.
<!-- @end -->
