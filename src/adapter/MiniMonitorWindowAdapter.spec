#! Package specLangSpectate:adapter
#! Native secondary-window adapter implementing [IMiniMonitorWindowPort] and owning chart adapters.

## Manages [SuitSecondaryWindow] instances and per-window [ChartUiAdapter] lifetimes.
Class of IMiniMonitorWindowPort is MiniMonitorWindowAdapter{
	replace [String] is namespace: ['specLangSpectate', 'adapter'];

	merge [[String]] is using: [
		['base', 'struct', [Array, Map]],
		['base', 'suit', [SuitApp, SuitSecondaryWindow]],
		['specLangSpectate', 'adapter', ChartUiAdapter],
		['specLangSpectate', 'coordinator', 'interfaces', [IMiniMonitorCoordinator, IMiniMonitorWindowPort]],
		['specLangSpectate', 'view', MiniMonitorView]
	];

	local SuitApp is app;
	local Map[String, SuitSecondaryWindow] is windows: Map();
	local Map[String, ChartUiAdapter] is chartAdapters: Map();
	local Function(String) is onClosed: local Function(String is _key){};

	## Initializes [MiniMonitorWindowAdapter] bound to [app].
	replace Function is init(SuitApp is app){
		:app: app;
	}

	## Registers the callback invoked whenever a secondary window closes (by user or process exit).
	Function is setOnClosed(Function(String) is handler){
		onClosed: handler;
	}

	local Function is releaseAdapter(String is key){
		if { chartAdapters:has(key: key) } then {
			local ChartUiAdapter is dummy: ();
			chartAdapters:get(key: key, default: dummy):dispose();
			chartAdapters:remove(key: key);
		}
	}

	## Opens a new native secondary window for [mini] under registry [key].
	replace Function is openWindow(IMiniMonitorCoordinator is mini, String is key){
		local ChartUiAdapter is charts: ();
		local Function(String) is closedCb: onClosed;
		local SuitSecondaryWindow is sec: app:openSecondaryWindow(
			title: mini:windowTitle(),
			width: 440,
			height: 290,
			decorated: true,
			root: MiniMonitorView:build(mini: mini, charts: charts),
			onCloseRequest: local Function of Boolean(){
				windows:remove(key: key);
				releaseAdapter(key: key);
				closedCb(key);
				return true;
			}
		);
		chartAdapters:set(key: key, value: charts);
		windows:set(key: key, value: sec);
	}

	## Applies borderless always-on-top move-lock state for [key].
	replace Function is setPinned(String is key, Boolean is pinned){
		if { !windows:has(key: key) } then { return; }
		local SuitSecondaryWindow is dummy: ();
		local SuitSecondaryWindow is sw: windows:get(key: key, default: dummy);
		sw:setDecorated(enabled: !pinned);
		sw:setAlwaysOnTop(enabled: pinned);
		sw:setMoveLocked(locked: pinned);
	}

	## Applies window opacity percentage (`20..100`) for [key].
	replace Function is setOpacity(String is key, Int is percent){
		if { !windows:has(key: key) } then { return; }
		local SuitSecondaryWindow is dummy: ();
		windows:get(key: key, default: dummy):setOpacity(percent: percent);
	}

	## Closes the secondary window associated with [key] and disposes its [ChartUiAdapter].
	replace Function is close(String is key){
		if { windows:has(key: key) } then {
			local SuitSecondaryWindow is dummy: ();
			local SuitSecondaryWindow is sw: windows:get(key: key, default: dummy);
			windows:remove(key: key);
			app:closeSecondaryWindow(sec: sw);
		}
		releaseAdapter(key: key);
		local Function(String) is closedCb: onClosed;
		closedCb(key);
	}

	## Disposes all tracked [ChartUiAdapter] subscriptions during shutdown.
	Function is disposeAll(){
		local Array of String is ks: chartAdapters:keys();
		times ks:length() { (Int is i)
			releaseAdapter(key: ks:get(index: i, default: ''));
		}
	}
}
