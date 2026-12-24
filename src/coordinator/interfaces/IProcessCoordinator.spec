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
	##
	## @return: Reactive list emitter of root process tree nodes.
	Function of ListEmitter of TreeNode is processTreeRoots();

	## Emits structured [TableRow]s (cells, numeric sort keys, tint, row key) for the Process Grid tab.
	##
	## @return: Reactive list emitter of process grid rows.
	Function of ListEmitter of TableRow is processGridRows();

	## Emits the summary bar text (`<count> · <cpu>% CPU · <mem> GB`).
	##
	## @return: Reactive text emitter for the unfiltered filter-scope statistics.
	Function of TextEmitter is processSummary();

	## Emits the ordered labels for the User/System filter dropdown.
	##
	## @return: Reactive string-list emitter of filter labels.
	Function of StringListEmitter is processFilterOptions();

	## Emits the selected index in [processFilterOptions].
	##
	## @return: Reactive integer emitter of the active filter index.
	Function of IntEmitter is processFilterIndex();

	## Emits the current as-you-type search query.
	##
	## @return: Reactive text emitter of the search filter string.
	Function of TextEmitter is searchQuery();

	## Returns the process actions supported by the host OS in display order.
	##
	## @return: Ordered list of supported [ProcessAction] values.
	Function of [ProcessAction] is supportedActions();

	## Returns `true` if the host OS supports pausing processes.
	##
	## @return: Whether the Pause action button should be visible.
	Function of Boolean is canPause();

	## Returns `true` if the host OS supports resuming processes.
	##
	## @return: Whether the Resume action button should be visible.
	Function of Boolean is canResume();

	## Returns `true` if the host OS supports interrupting processes.
	##
	## @return: Whether the Interrupt action button should be visible.
	Function of Boolean is canInterrupt();

	## Returns `true` if the host OS supports reloading processes (SIGHUP).
	##
	## @return: Whether the Reload action button should be visible.
	Function of Boolean is canReload();

	## Returns `true` if the host OS supports graceful termination.
	##
	## @return: Whether the Terminate action button should be visible.
	Function of Boolean is canTerminate();

	## Returns `true` if the host OS supports force-killing processes.
	##
	## @return: Whether the Kill action button should be visible.
	Function of Boolean is canKill();

	## Returns the pre-loaded SVG markup for the Pause action icon.
	##
	## @return: SVG source string.
	Function of String is pauseIcon();

	## Returns the pre-loaded SVG markup for the Resume action icon.
	##
	## @return: SVG source string.
	Function of String is resumeIcon();

	## Returns the pre-loaded SVG markup for the Interrupt action icon.
	##
	## @return: SVG source string.
	Function of String is interruptIcon();

	## Returns the pre-loaded SVG markup for the Reload action icon.
	##
	## @return: SVG source string.
	Function of String is reloadIcon();

	## Returns the pre-loaded SVG markup for the Terminate action icon.
	##
	## @return: SVG source string.
	Function of String is terminateIcon();

	## Returns the pre-loaded SVG markup for the Kill action icon.
	##
	## @return: SVG source string.
	Function of String is killIcon();

	## Emits whether the confirmation toast overlay is visible.
	##
	## @return: Reactive boolean emitter for toast visibility.
	Function of BoolEmitter is confirmVisible();

	## Emits the confirmation toast title.
	##
	## @return: Reactive text emitter for the toast heading.
	Function of TextEmitter is confirmTitle();

	## Emits the confirmation toast message.
	##
	## @return: Reactive text emitter for the toast body.
	Function of TextEmitter is confirmMessage();

	## Emits the confirmation toast severity [ToastKind].
	##
	## @return: Reactive enum emitter of toast severity.
	Function of EnumEmitter of ToastKind is confirmKind();

	## Emits the confirmation toast primary button label.
	##
	## @return: Reactive text emitter for the confirm button label.
	Function of TextEmitter is confirmActionLabel();

	## Emits the currently selected process ID, or `-1` when none is selected.
	##
	## @return: Reactive integer emitter for the selected PID.
	Function of IntEmitter is selectedPid();

	## Handles User/System filter dropdown changes to [idx].
	##
	## @param idx: Zero-based index into [processFilterOptions].
	Function is onProcessFilterChange(Int is idx);

	## Updates the as-you-type search query to [query].
	##
	## @param query: Raw search input string.
	Function is onSearchQueryChange(String is query);

	## Tracks expanded/collapsed state when [node] is toggled in the Process Tree.
	##
	## @param node: Toggled [TreeNode].
	Function is onTreeNodeToggle(TreeNode is node);

	## Tracks the selected process when [node] is selected in the Process Tree.
	##
	## @param node: Selected [TreeNode].
	Function is onTreeNodeSelect(TreeNode is node);

	## Opens a mini per-process monitor window for [node] when double-clicked or clicked via link.
	##
	## @param node: Activated [TreeNode].
	Function is onTreeNodeOpen(TreeNode is node);

	## Tracks the selected process key (PID string) from the Process Grid.
	##
	## @param key: Row key (stringified PID).
	Function is onGridKeySelect(String is key);

	## Opens a mini per-process monitor window for the Process Grid row [key] (PID string).
	##
	## @param key: Row key (stringified PID).
	Function is onGridKeyOpen(String is key);

	## Requests confirmation for sending [action] to the selected process.
	##
	## @param action: Process control action to confirm.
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
