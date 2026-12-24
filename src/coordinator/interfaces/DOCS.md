# `specLangSpectate:coordinator:interfaces` Symbol Guides

Design rationale for Spectate's interface-hoisting and port-isolation contracts.

<!-- @before specLangSpectate:coordinator:interfaces:IProcessCoordinator -->
`IProcessCoordinator` illustrates CIMV's **Interface Hoisting** rule: rather than passing 20+ loose emitters and closures into `ProcessTreeView`, `ProcessGridView`, `ProcessFooterView`, and `ProcessConfirmOverlay`, each view accepts a single `IProcessCoordinator` and binds widgets directly to its emitters and first-class method references (`onClick: proc:pauseSelected`, `onSelectKey: proc:onGridKeySelect`).
<!-- @end -->

<!-- @before specLangSpectate:coordinator:interfaces:IShellSettingsStore -->
Settings persistence is split along Interface Segregation boundaries: `ShellCoordinator` depends solely on `IShellSettingsStore` while `ActivityCoordinator` depends solely on `IActivitySettingsStore`. `AppConfigStore` implements both via Spec multiple inheritance (`Class of IShellSettingsStore, IActivitySettingsStore is AppConfigStore`).
<!-- @end -->

<!-- @before specLangSpectate:coordinator:interfaces:IProcessProvider -->
Every OS syscall used by `ProcessCoordinator` — including `selfPid()`, `threadCount()`, and `currentUser()` — is routed through `IProcessProvider` so headless `SpecUnit` tests run deterministically with `FakeProcessProvider` and zero live OS coupling.
<!-- @end -->
