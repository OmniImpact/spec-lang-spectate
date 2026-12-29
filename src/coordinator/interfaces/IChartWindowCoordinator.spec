#! Package specLangSpectate:coordinator:interfaces
#! Shared capability contract for chart history time-window footer controls.

## Exposes reactive window popover state and intents bound by [WindowControlChrome].
Interface is IChartWindowCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, TextEmitter]]
	];

	## Emits the active history window button label (e.g. `'30s'`).
	TextEmitter is windowLabel;

	## Emits the editable text inside the history window popover input.
	TextEmitter is windowInput;

	## Emits whether the history-window popover is open.
	BoolEmitter is windowPopoverOpen;

	## Toggles the history-window duration popover.
	Function is toggleWindowPopover();

	## Closes the history-window duration popover.
	Function is closeWindowPopover();

	## Updates the editable text in the history-window popover.
	Function is onWindowInputChange(String is raw);

	## Parses and applies the requested history window in seconds, closing the popover.
	Function is applyWindowSeconds(String is raw);

	## Applies the current [windowInput] text as the history window and closes the popover.
	Function is applyPendingWindowSeconds();
}
