#! Package specLangSpectate:coordinator
#! Shell coordinator managing tabs, refresh interval, theme persistence, and About dialog state.

## Implementation of [IShellCoordinator].
Class of IShellCoordinator is ShellCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, EnumEmitter, IntEmitter, StringListEmitter, TextEmitter]],
		['specLangSpectate', 'coordinator', 'interfaces', [IIconProvider, IRefreshListener, IShellCoordinator, IShellSettingsStore]],
		['specLangSpectate', 'model', AppTheme],
		['specLangSpectate', 'util', [MonitorIcons, MonitorLabels, MonitorTab, RefreshRate]]
	];

	local [MonitorTab] is tabs: [
		MonitorTab:PROCESS_TREE,
		MonitorTab:PROCESS_GRID,
		MonitorTab:ACTIVITY_MONITOR,
		MonitorTab:DISK_STATUS,
		MonitorTab:SYSTEM_NETWORK
	];
	local [String] is titles: [
		MonitorTab:PROCESS_TREE:value(),
		MonitorTab:PROCESS_GRID:value(),
		MonitorTab:ACTIVITY_MONITOR:value(),
		MonitorTab:DISK_STATUS:value(),
		MonitorTab:SYSTEM_NETWORK:value()
	];
	local [RefreshRate] is rates: [
		RefreshRate:FAST_200,
		RefreshRate:FAST_500,
		RefreshRate:NORMAL_1S,
		RefreshRate:SLOW_2S,
		RefreshRate:SLOW_5S,
		RefreshRate:SLOW_10S
	];
	local IShellSettingsStore is store;
	local IIconProvider is icons;
	local [IRefreshListener] is refreshListeners: [];
	replace StringListEmitter is tabTitles: (initial: titles);
	replace IntEmitter is selectedTab: (initial: 2);
	replace StringListEmitter is refreshRateOptions: (initial: ShellCoordinator:buildRateLabels(list: rates));
	replace IntEmitter is refreshRateIndex: (initial: ShellCoordinator:indexForRateMs(list: rates, targetMs: RefreshRate:NORMAL_1S:value()));
	replace EnumEmitter of AppTheme is theme: (initial: AppTheme:LIGHT);
	replace TextEmitter is themeLabel: (initial: MonitorLabels:LIGHT);
	replace TextEmitter is themeIcon: (initial: '');
	replace BoolEmitter is aboutOpen: (initial: false);
	replace TextEmitter is shortcutHint: (initial: ShellCoordinator:hintForTab(tab: MonitorTab:ACTIVITY_MONITOR));

	local held Function of String is hintForTab(MonitorTab is tab){
		return match(on: tab, when: [
			MonitorTab:PROCESS_TREE:     { 'Del Terminate · Esc Cancel · Ctrl+1–5 Tabs' },
			MonitorTab:PROCESS_GRID:     { 'Del Terminate · Esc Cancel · Ctrl+1–5 Tabs' },
			MonitorTab:ACTIVITY_MONITOR: { 'Ctrl+B Cores · Ctrl+T Temp · Ctrl+S Swap' },
			MonitorTab:DISK_STATUS:      { 'Ctrl+1–5 Tabs · Ctrl+D Theme' },
			MonitorTab:SYSTEM_NETWORK:   { 'Ctrl+1–5 Tabs · Ctrl+D Theme' }
		]);
	}

	local held Function of String is labelForRate(RefreshRate is rate){
		return match(on: rate, when: [
			RefreshRate:FAST_200:  { '0.2s' },
			RefreshRate:FAST_500:  { '0.5s' },
			RefreshRate:NORMAL_1S: { '1s' },
			RefreshRate:SLOW_2S:   { '2s' },
			RefreshRate:SLOW_5S:   { '5s' },
			RefreshRate:SLOW_10S:  { '10s' }
		]);
	}

	local held Function of [String] is buildRateLabels([RefreshRate] is list){
		local [String] is out: [];
		times list:length() { (Int is i)
			out:push(item: ShellCoordinator:labelForRate(rate: list:get(index: i, default: RefreshRate:NORMAL_1S)));
		}
		return out;
	}

	local held Function of Int is indexForRateMs([RefreshRate] is list, Int is targetMs){
		times list:length() { (Int is i)
			if { list:get(index: i, default: RefreshRate:NORMAL_1S):value() == targetMs } then { return i; }
		}
		return 2;
	}

	## Initializes [ShellCoordinator] with [store] and [icons].
	replace Function is init(
		IShellSettingsStore is store,
		IIconProvider is icons
	){
		:store: store;
		:icons: icons;
		applyThemeState(next: store:loadTheme());
		local Int is savedRate: store:loadRefreshRateMs();
		refreshRateIndex:emit(value: ShellCoordinator:indexForRateMs(list: rates, targetMs: savedRate));
		local Int is savedTab: store:loadSelectedTab();
		if { savedTab >= 0 && savedTab < titles:length() } then {
			selectedTab:emit(value: savedTab);
			shortcutHint:emit(value: ShellCoordinator:hintForTab(tab: tabs:get(index: savedTab, default: MonitorTab:PROCESS_TREE)));
		}
	}

	## Registers an [IRefreshListener] notified whenever the user selects a new refresh interval.
	Function is addRefreshListener(IRefreshListener is listener){
		refreshListeners:push(item: listener);
	}

	## Returns the currently active [MonitorTab].
	Function of MonitorTab is activeTab(){
		return tabs:get(index: selectedTab:current(), default: MonitorTab:ACTIVITY_MONITOR);
	}

	local Function is applyThemeState(AppTheme is next){
		local Boolean is isDark: next == AppTheme:DARK;
		theme:emit(value: next);
		themeLabel:emit(value: if { isDark } then { MonitorLabels:DARK } else { MonitorLabels:LIGHT });
		themeIcon:emit(value: icons:icon(path: if { isDark } then { MonitorIcons:MOON } else { MonitorIcons:SUN }));
	}

	replace Function of Int is refreshRateMs(){
		rates:get(index: refreshRateIndex:current(), default: RefreshRate:NORMAL_1S):value()
	}

	replace Function of String is aboutIcon(){ icons:icon(path: MonitorIcons:ABOUT) }
	replace Function of String is refreshIcon(){ icons:icon(path: MonitorIcons:REFRESH_CLOCK) }

	replace Function is onTabChange(Int is idx){
		if { idx < 0 || idx >= titles:length() } then { return; }
		selectedTab:emit(value: idx);
		shortcutHint:emit(value: ShellCoordinator:hintForTab(tab: tabs:get(index: idx, default: MonitorTab:PROCESS_TREE)));
		store:saveSelectedTab(index: idx);
	}

	replace Function is onRefreshRateChange(Int is idx){
		if { idx < 0 || idx >= rates:length() } then { return; }
		refreshRateIndex:emit(value: idx);
		local Int is ms: rates:get(index: idx, default: RefreshRate:NORMAL_1S):value();
		store:saveRefreshRateMs(ms: ms);
		times refreshListeners:length() { (Int is i)
			refreshListeners:get(index: i):onRefreshMsChanged(ms: ms);
		}
	}

	replace Function is toggleTheme(){
		local AppTheme is next: if({ theme:current() == AppTheme:DARK }, { AppTheme:LIGHT }, { AppTheme:DARK });
		applyThemeState(next: next);
		store:saveTheme(theme: next);
	}

	replace Function is openAbout(){ aboutOpen:emit(value: true); }
}
