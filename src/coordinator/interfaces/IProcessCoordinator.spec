#! Package specLangSpectate:coordinator:interfaces
#! Narrow UI-agnostic capability contract for Process Tree, Process Grid, filtering, and actions.

## Drives Process Tree, Process Grid, shared summary/action bars, and confirmation overlay.
Interface is IProcessCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, EnumEmitter, IntEmitter, ListEmitter, StringListEmitter, TextEmitter]],
		['specLangSpectate', 'model', [NoticeKind, ProcessGridRow, ProcessTreeRow]]
	];

	## Emits the root [ProcessTreeRow]s for the Process Tree tab.
	ListEmitter of ProcessTreeRow is processTreeRoots;

	## Emits pure [ProcessGridRow]s for the Process Grid tab.
	ListEmitter of ProcessGridRow is processGridRows;

	## Emits the summary bar text (`<count> · <cpu>% CPU · <mem> GB`).
	TextEmitter is processSummary;

	## Emits the ordered labels for the User/System filter dropdown.
	StringListEmitter is processFilterOptions;

	## Emits the selected index in [processFilterOptions].
	IntEmitter is processFilterIndex;

	## Emits the current as-you-type search query.
	TextEmitter is searchQuery;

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

	## Emits whether the confirmation overlay is visible.
	BoolEmitter is confirmVisible;

	## Emits the confirmation overlay title.
	TextEmitter is confirmTitle;

	## Emits the confirmation overlay message.
	TextEmitter is confirmMessage;

	## Emits the confirmation overlay severity [NoticeKind].
	EnumEmitter of NoticeKind is confirmKind;

	## Emits the confirmation overlay primary button label.
	TextEmitter is confirmActionLabel;

	## Emits the currently selected process ID, or `-1` when none is selected.
	IntEmitter is selectedPid;

	## Handles User/System filter dropdown changes to [idx].
	Function is onProcessFilterChange(Int is idx);

	## Updates the as-you-type search query to [query].
	Function is onSearchQueryChange(String is query);

	## Tracks expanded/collapsed state when node [id] is toggled in the Process Tree.
	Function is onTreeNodeToggle(String is id, Boolean is expanded);

	## Tracks the selected process when node [id] is selected in the Process Tree.
	Function is onTreeNodeSelect(String is id);

	## Opens a mini per-process monitor window for node [id].
	Function is onTreeNodeOpen(String is id);

	## Opens a summed group mini-monitor window when the badge for [id] is clicked.
	Function is onTreeBadgeClick(String is id);

	## Tracks the selected process key (PID string) from the Process Grid.
	Function is onGridKeySelect(String is key);

	## Opens a mini per-process monitor window for the Process Grid row [key].
	Function is onGridKeyOpen(String is key);

	## Opens a summed group mini-monitor window when the Process Grid badge for [key] is clicked.
	Function is onGridKeyBadgeClick(String is key);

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

	## Executes the pending confirmed process action and hides the overlay.
	Function is confirmPendingAction();

	## Dismisses the pending confirmation overlay without acting.
	Function is cancelPendingAction();
}
