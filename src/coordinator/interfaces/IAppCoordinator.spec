#! Package specLangSpectate:coordinator:interfaces
#! Capability contract driving [AppView] for spec-lang-spectate.

## Coordinator interface for [AppView].
Interface is IAppCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['base', 'signal', [BoolEmitter, EnumEmitter, IntEmitter, ListEmitter, StringListEmitter, TextEmitter]],
		['base', 'sys', ProcessAction],
		['base', 'wardrobe', [ToastKind, TreeNode]],
		['specLangSpectate', 'model', ProcessGridRow]
	];

	## Emits the ordered titles for the top-level tabs.
	Function of StringListEmitter is tabTitles();

	## Emits the index of the currently selected tab.
	Function of IntEmitter is selectedTab();

	## Emits the status text displayed in the bottom bar.
	Function of TextEmitter is statusText();

	## Emits the ordered labels for the refresh-rate dropdown.
	Function of StringListEmitter is refreshRateOptions();

	## Emits the selected index in [refreshRateOptions].
	Function of IntEmitter is refreshRateIndex();

	## Returns the active refresh interval in milliseconds.
	Function of Int is refreshRateMs();

	## Emits the active [ThemePreset] (`LIGHT` or `DARK`).
	Function of EnumEmitter of ThemePreset is themePreset();

	## Emits the label shown on the theme toggle button.
	Function of TextEmitter is themeLabel();

	## Emits the SVG source shown on the theme toggle button.
	Function of TextEmitter is themeIconSvg();

	## Emits the SVG source shown on the About button.
	Function of TextEmitter is aboutIconSvg();

	## Emits the SVG source shown next to the refresh-rate dropdown.
	Function of TextEmitter is refreshIconSvg();

	## Emits the ordered labels for the process filter dropdown.
	Function of StringListEmitter is processFilterOptions();

	## Emits the selected index in [processFilterOptions].
	Function of IntEmitter is processFilterIndex();

	## Emits the current as-you-type process search query.
	Function of TextEmitter is searchQuery();

	## Emits whether the About dialog is open.
	Function of BoolEmitter is aboutOpen();

	## Emits the root [TreeNode]s for the Process Tree tab.
	Function of ListEmitter of TreeNode is processTreeRoots();

	## Emits table rows (`[PID, Name, User, Group, PPID, CPU, Memory]`) with numeric sort keys for the Process Grid tab.
	Function of ListEmitter of ProcessGridRow is processGridRows();

	## Emits the shared summary bar text (`<count> · <cpu>% CPU · <mem> GB`).
	Function of TextEmitter is processSummary();

	## Returns the process actions supported by the host OS in display order.
	Function of [ProcessAction] is supportedActions();

	## Returns the display label for process [action].
	Function of String is actionLabel(ProcessAction is action);

	## Returns the SVG icon source for process [action].
	Function of String is actionIconSvg(ProcessAction is action);

	## Emits whether the confirmation toast overlay is visible.
	Function of BoolEmitter is confirmVisible();

	## Emits the confirmation toast title.
	Function of TextEmitter is confirmTitle();

	## Emits the confirmation toast message.
	Function of TextEmitter is confirmMessage();

	## Emits the confirmation toast severity [ToastKind].
	Function of EnumEmitter of ToastKind is confirmKind();

	## Emits the label for the confirmation toast primary action button.
	Function of TextEmitter is confirmActionLabel();

	## Emits the currently selected process ID, or `-1` when none is selected.
	Function of IntEmitter is selectedPid();

	## Handles tab selection changes to [idx].
	Function is onTabChange(Int is idx);

	## Handles refresh-rate dropdown changes to [idx].
	Function is onRefreshRateChange(Int is idx);

	## Handles process filter dropdown changes to [idx].
	Function is onProcessFilterChange(Int is idx);

	## Updates the as-you-type process search query to [query].
	Function is onSearchQueryChange(String is query);

	## Tracks expanded/collapsed state when [node] is toggled in the Process Tree.
	Function is onTreeNodeToggle(TreeNode is node);

	## Tracks the selected process when [node] is selected in the Process Tree.
	Function is onTreeNodeSelect(TreeNode is node);

	## Tracks the selected process PID from the Process Grid.
	Function is onGridPidSelect(Int is pid);

	## Requests confirmation for sending [action] to the selected process.
	Function is onProcessAction(ProcessAction is action);

	## Executes the pending confirmed process action and hides the toast.
	Function is confirmPendingAction();

	## Dismisses the pending confirmation toast without acting.
	Function is cancelPendingAction();

	## Toggles between light and dark theme presets and persists the choice.
	Function is toggleTheme();

	## Opens the About dialog.
	Function is openAbout();

	## Closes the About dialog.
	Function is closeAbout();
}
