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
	Function of ListEmitter of TreeNode is processTreeRoots();

	## Emits structured [TableRow]s (cells, numeric sort keys, tint, row key) for the Process Grid tab.
	Function of ListEmitter of TableRow is processGridRows();

	## Emits the summary bar text (`<count> · <cpu>% CPU · <mem> GB`).
	Function of TextEmitter is processSummary();

	## Emits the ordered labels for the User/System filter dropdown.
	Function of StringListEmitter is processFilterOptions();

	## Emits the selected index in [processFilterOptions].
	Function of IntEmitter is processFilterIndex();

	## Emits the current as-you-type search query.
	Function of TextEmitter is searchQuery();

	## Returns the process actions supported by the host OS in display order.
	Function of [ProcessAction] is supportedActions();

	## Emits whether the confirmation toast overlay is visible.
	Function of BoolEmitter is confirmVisible();

	## Emits the confirmation toast title.
	Function of TextEmitter is confirmTitle();

	## Emits the confirmation toast message.
	Function of TextEmitter is confirmMessage();

	## Emits the confirmation toast severity [ToastKind].
	Function of EnumEmitter of ToastKind is confirmKind();

	## Emits the confirmation toast primary button label.
	Function of TextEmitter is confirmActionLabel();

	## Emits the currently selected process ID, or `-1` when none is selected.
	Function of IntEmitter is selectedPid();

	## Handles User/System filter dropdown changes to [idx].
	Function is onProcessFilterChange(Int is idx);

	## Updates the as-you-type search query to [query].
	Function is onSearchQueryChange(String is query);

	## Tracks expanded/collapsed state when [node] is toggled in the Process Tree.
	Function is onTreeNodeToggle(TreeNode is node);

	## Tracks the selected process when [node] is selected in the Process Tree.
	Function is onTreeNodeSelect(TreeNode is node);

	## Tracks the selected process key (PID string) from the Process Grid.
	Function is onGridKeySelect(String is key);

	## Requests confirmation for sending [action] to the selected process.
	Function is onProcessAction(ProcessAction is action);

	## Executes the pending confirmed process action and hides the toast.
	Function is confirmPendingAction();

	## Dismisses the pending confirmation toast without acting.
	Function is cancelPendingAction();
}
