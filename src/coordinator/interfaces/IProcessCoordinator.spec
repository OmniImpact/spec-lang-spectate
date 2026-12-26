#! Package specLangSpectate:coordinator:interfaces
#! Narrow capability contract for Process Tree, Process Grid, filtering, and process actions.

## Drives Process Tree, Process Grid, shared summary/action bars, and confirmation toast.
Interface is IProcessCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, EnumEmitter, IntEmitter, ListEmitter, StringListEmitter, TextEmitter]],
		['base', 'sys', ProcessAction],
		['base', 'wardrobe', [TableRow, ToastKind, TreeNode]]
	];

	## Emits the root [TreeNode]s for the Process Tree tab.
	ListEmitter of TreeNode is processTreeRoots;

	## Emits structured [TableRow]s (cells, numeric sort keys, tint, row key) for the Process Grid tab.
	ListEmitter of TableRow is processGridRows;

	## Emits the summary bar text (`<count> · <cpu>% CPU · <mem> GB`).
	TextEmitter is processSummary;

	## Emits the ordered labels for the User/System filter dropdown.
	StringListEmitter is processFilterOptions;

	## Emits the selected index in [processFilterOptions].
	IntEmitter is processFilterIndex;

	## Emits the current as-you-type search query.
	TextEmitter is searchQuery;

	## Returns the process actions supported by the host OS in display order.
	##
	## @return: Ordered list of supported [ProcessAction] values.
	Function of [ProcessAction] is supportedActions();

	## Returns `true` if the host OS supports pausing processes.
	Function of Boolean is canPause();

	## Returns `true` if the host OS supports resuming processes.
	Function of Boolean is canResume();

	## Returns `true` if the host OS supports interrupting processes.
	Function of Boolean is canInterrupt();

	## Returns `true` if the host OS supports reloading processes (SIGHUP).
	Function of Boolean is canReload();

	## Returns `true` if the host OS supports graceful termination.
	Function of Boolean is canTerminate();

	## Returns `true` if the host OS supports force-killing processes.
	Function of Boolean is canKill();

	## Returns the pre-loaded SVG markup for the Pause action icon.
	Function of String is pauseIcon();

	## Returns the pre-loaded SVG markup for the Resume action icon.
	Function of String is resumeIcon();

	## Returns the pre-loaded SVG markup for the Interrupt action icon.
	Function of String is interruptIcon();

	## Returns the pre-loaded SVG markup for the Reload action icon.
	Function of String is reloadIcon();

	## Returns the pre-loaded SVG markup for the Terminate action icon.
	Function of String is terminateIcon();

	## Returns the pre-loaded SVG markup for the Kill action icon.
	Function of String is killIcon();

	## Emits whether the confirmation toast overlay is visible.
	BoolEmitter is confirmVisible;

	## Emits the confirmation toast title.
	TextEmitter is confirmTitle;

	## Emits the confirmation toast message.
	TextEmitter is confirmMessage;

	## Emits the confirmation toast severity [ToastKind].
	EnumEmitter of ToastKind is confirmKind;

	## Emits the confirmation toast primary button label.
	TextEmitter is confirmActionLabel;

	## Emits the currently selected process ID, or `-1` when none is selected.
	IntEmitter is selectedPid;

	## Handles User/System filter dropdown changes to [idx].
	Function is onProcessFilterChange(Int is idx);

	## Updates the as-you-type search query to [query].
	Function is onSearchQueryChange(String is query);

	## Tracks expanded/collapsed state when [node] is toggled in the Process Tree.
	Function is onTreeNodeToggle(TreeNode is node);

	## Tracks the selected process when [node] is selected in the Process Tree.
	Function is onTreeNodeSelect(TreeNode is node);

	## Opens a mini per-process monitor window for [node] when double-clicked or clicked via link.
	Function is onTreeNodeOpen(TreeNode is node);

	## Opens a summed group mini-monitor window for [node] and all its descendants when its badge is clicked.
	Function is onTreeBadgeClick(TreeNode is node);

	## Tracks the selected process key (PID string) from the Process Grid.
	Function is onGridKeySelect(String is key);

	## Opens a mini per-process monitor window for the Process Grid row [key] (PID string).
	Function is onGridKeyOpen(String is key);

	## Opens a summed group mini-monitor window when the Process Grid badge for [key] is clicked.
	Function is onGridKeyBadgeClick(String is key);

	## Requests confirmation for sending [action] to the selected process.
	Function is onProcessAction(ProcessAction is action);

	## Requests confirmation to pause the currently selected process.
	Function is pauseSelected();

	## Requests confirmation to resume the currently selected process.
	Function is resumeSelected();

	## Requests confirmation to interrupt the currently selected process.
	Function is interruptSelected();

	## Requests confirmation to reload the currently selected process.
	Function is reloadSelected();

	## Requests confirmation to gracefully terminate the currently selected process.
	Function is terminateSelected();

	## Requests confirmation to force-kill the currently selected process.
	Function is killSelected();

	## Executes the pending confirmed process action and hides the toast.
	Function is confirmPendingAction();

	## Dismisses the pending confirmation toast without acting.
	Function is cancelPendingAction();
}
