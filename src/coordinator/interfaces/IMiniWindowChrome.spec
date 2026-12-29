#! Package specLangSpectate:coordinator:interfaces
#! Shared pin/opacity chrome contract for secondary mini-monitor windows.

## Common window title, pin toggle, and opacity slider contract for mini-monitor coordinators.
Interface is IMiniWindowChrome{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, FloatEmitter]]
	];

	## Returns the window title for the secondary mini-monitor window.
	Function of String is windowTitle();

	## Emits whether the opacity slider popover is open.
	BoolEmitter is opacityOpen;

	## Emits the current window opacity percentage (`20.0..100.0`).
	FloatEmitter is opacityPct;

	## Returns the SVG markup for the pin toggle button icon.
	Function of String is pinIcon();

	## Returns the SVG markup for the opacity slider button icon.
	Function of String is opacityIcon();

	## Toggles pinned borderless always-on-top lock state.
	Function is togglePin();

	## Toggles the opacity slider popover visibility.
	Function is toggleOpacityPopover();

	## Applies a new window opacity percentage (`20.0..100.0`).
	Function is onOpacityChange(Float is pct);
}
