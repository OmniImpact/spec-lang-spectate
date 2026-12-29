#! Package specLangSpectate:coordinator
#! Shared pin, opacity, and window-control state for secondary mini-monitor coordinators.

## Encapsulates pin toggle, opacity clamping/popover state, and control icons for mini-monitors.
Class is MiniWindowControls{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, FloatEmitter]],
		['specLangSpectate', 'coordinator', 'interfaces', [IIconProvider, IMiniMonitorWindowPort]],
		['specLangSpectate', 'util', MonitorIcons]
	];

	local String is windowKey: '';
	local IIconProvider is icons;
	local IMiniMonitorWindowPort is windowPort;
	local Boolean is pinnedState: false;

	## Emits whether the opacity slider popover is open.
	BoolEmitter is opacityOpen: (initial: false);
	## Emits the current window opacity percentage (`20.0..100.0`).
	FloatEmitter is opacityPct: (initial: 100.0);

	## Initializes [MiniWindowControls] bound to [windowKey], [icons], and [windowPort].
	replace Function is init(String is windowKey, IIconProvider is icons, IMiniMonitorWindowPort is windowPort){
		:windowKey: windowKey;
		:icons: icons;
		:windowPort: windowPort;
	}

	## Returns the SVG markup for the pin toggle icon.
	Function of String is pinIcon(){ icons:icon(path: MonitorIcons:PIN) }

	## Returns the SVG markup for the opacity slider icon.
	Function of String is opacityIcon(){ icons:icon(path: MonitorIcons:OPACITY) }

	## Toggles pinned borderless always-on-top lock state via [windowPort].
	Function is togglePin(){
		pinnedState: !pinnedState;
		windowPort:setPinned(key: windowKey, pinned: pinnedState);
	}

	## Toggles the opacity slider popover visibility.
	Function is toggleOpacityPopover(){
		opacityOpen:emit(value: !opacityOpen:current());
	}

	## Clamps [pct] to `20.0..100.0`, emits it, and applies it via [windowPort].
	Function is onOpacityChange(Float is pct){
		local Float is clamped: if({ pct < 20.0 }, { 20.0 }, { if({ pct > 100.0 }, { 100.0 }, { pct }) });
		opacityPct:emit(value: clamped);
		windowPort:setOpacity(key: windowKey, percent: (clamped + 0.5) as Int);
	}
}
