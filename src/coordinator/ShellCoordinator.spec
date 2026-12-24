#! Package specLangSpectate:coordinator
#! Shell coordinator managing tabs, refresh interval, theme persistence, and About dialog state.

## Implementation of [IShellCoordinator].
Class of IShellCoordinator is ShellCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['base', 'signal', [BoolEmitter, EnumEmitter, IntEmitter, StringListEmitter, TextEmitter]],
		['specLangSpectate', 'coordinator', 'interfaces', [IShellCoordinator, IShellSettingsStore]],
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
	local Function(Int) is onRefreshMsChanged: local Function(Int is _ms){};
	local StringListEmitter is tabTitlesEm: (initial: titles);
	local IntEmitter is selectedTabEm: (initial: 2);
	local StringListEmitter is refreshRateOptionsEm: (initial: ShellCoordinator:buildRateLabels(list: rates));
	local IntEmitter is refreshRateIndexEm: (initial: ShellCoordinator:indexForRateMs(list: rates, targetMs: RefreshRate:NORMAL_1S:value()));
	local EnumEmitter of ThemePreset is themePresetEm: (initial: ThemePreset:LIGHT);
	local TextEmitter is themeLabelEm: (initial: MonitorLabels:LIGHT);
	local BoolEmitter is isDarkThemeEm: (initial: false);
	local BoolEmitter is isLightThemeEm: (initial: true);
	local BoolEmitter is aboutOpenEm: (initial: false);
	local TextEmitter is shortcutHintEm: (initial: ShellCoordinator:hintForTab(tab: MonitorTab:ACTIVITY_MONITOR));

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

	## Initializes [ShellCoordinator] with [store] and optional [onRefreshMsChanged] callback.
	##
	## @param store: Shell settings persistence port.
	## @param onRefreshMsChanged: Optional callback invoked when the user changes the refresh interval.
	replace Function is init(
		IShellSettingsStore is store,
		Function(Int) is onRefreshMsChanged: local Function(Int is _ms){}
	){
		:store: store;
		:onRefreshMsChanged: onRefreshMsChanged;
		applyThemeState(preset: store:loadThemePreset());
		local Int is savedRate: store:loadRefreshRateMs();
		refreshRateIndexEm:emit(value: ShellCoordinator:indexForRateMs(list: rates, targetMs: savedRate));
		local Int is savedTab: store:loadSelectedTab();
		if { savedTab >= 0 && savedTab < titles:length() } then {
			selectedTabEm:emit(value: savedTab);
			shortcutHintEm:emit(value: ShellCoordinator:hintForTab(tab: tabs:get(index: savedTab, default: MonitorTab:PROCESS_TREE)));
		}
	}

	local Function is applyThemeState(ThemePreset is preset){
		local Boolean is isDark: preset == ThemePreset:DARK;
		themePresetEm:emit(value: preset);
		themeLabelEm:emit(value: if({ isDark }, { MonitorLabels:DARK }, { MonitorLabels:LIGHT }));
		isDarkThemeEm:emit(value: isDark);
		isLightThemeEm:emit(value: !isDark);
	}

	replace Function of StringListEmitter is tabTitles(){ tabTitlesEm }
	replace Function of IntEmitter is selectedTab(){ selectedTabEm }
	replace Function of StringListEmitter is refreshRateOptions(){ refreshRateOptionsEm }
	replace Function of IntEmitter is refreshRateIndex(){ refreshRateIndexEm }

	replace Function of Int is refreshRateMs(){
		rates:get(index: refreshRateIndexEm:current(), default: RefreshRate:NORMAL_1S):value()
	}

	replace Function of EnumEmitter of ThemePreset is themePreset(){ themePresetEm }
	replace Function of TextEmitter is themeLabel(){ themeLabelEm }
	replace Function of BoolEmitter is isDarkTheme(){ isDarkThemeEm }
	replace Function of BoolEmitter is isLightTheme(){ isLightThemeEm }
	replace Function of BoolEmitter is aboutOpen(){ aboutOpenEm }
	replace Function of TextEmitter is shortcutHint(){ shortcutHintEm }
	replace Function of String is sunIcon(){ MonitorIcons:load(path: MonitorIcons:SUN) }
	replace Function of String is moonIcon(){ MonitorIcons:load(path: MonitorIcons:MOON) }
	replace Function of String is aboutIcon(){ MonitorIcons:load(path: MonitorIcons:ABOUT) }
	replace Function of String is refreshIcon(){ MonitorIcons:load(path: MonitorIcons:REFRESH_CLOCK) }

	replace Function is onTabChange(Int is idx){
		if { idx < 0 || idx >= titles:length() } then { return; }
		selectedTabEm:emit(value: idx);
		shortcutHintEm:emit(value: ShellCoordinator:hintForTab(tab: tabs:get(index: idx, default: MonitorTab:PROCESS_TREE)));
		store:saveSelectedTab(index: idx);
	}

	replace Function is onRefreshRateChange(Int is idx){
		if { idx < 0 || idx >= rates:length() } then { return; }
		refreshRateIndexEm:emit(value: idx);
		local Int is ms: rates:get(index: idx, default: RefreshRate:NORMAL_1S):value();
		store:saveRefreshRateMs(ms: ms);
		local Function(Int) is cb: onRefreshMsChanged;
		cb(ms);
	}

	replace Function is toggleTheme(){
		local ThemePreset is next: if({ themePresetEm:current() == ThemePreset:DARK }, { ThemePreset:LIGHT }, { ThemePreset:DARK });
		applyThemeState(preset: next);
		store:saveThemePreset(preset: next);
	}

	replace Function is openAbout(){ aboutOpenEm:emit(value: true); }
	replace Function is closeAbout(){ aboutOpenEm:emit(value: false); }
}
