#! Package specLangSpectate:coordinator
#! Shell coordinator managing tabs, refresh interval, theme persistence, and About dialog state.

## Implementation of [IShellCoordinator].
Class of IShellCoordinator is ShellCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['base', 'signal', [BoolEmitter, EnumEmitter, IntEmitter, StringListEmitter, TextEmitter]],
		['specLangSpectate', 'coordinator', 'interfaces', [ISettingsStore, IShellCoordinator]],
		['specLangSpectate', 'util', [MonitorTab, RefreshRate]]
	];

	local [String] is titles: [
		MonitorTab:PROCESS_TREE:value(),
		MonitorTab:PROCESS_GRID:value(),
		MonitorTab:ACTIVITY_MONITOR:value(),
		MonitorTab:DISK_STATUS:value()
	];
	local [String] is rateLabels: ['0.2s', '0.5s', '1s', '2s', '5s', '10s'];
	local [Int] is rateValuesMs: [
		RefreshRate:FAST_200:value(),
		RefreshRate:FAST_500:value(),
		RefreshRate:NORMAL_1S:value(),
		RefreshRate:SLOW_2S:value(),
		RefreshRate:SLOW_5S:value(),
		RefreshRate:SLOW_10S:value()
	];
	local ISettingsStore is store;
	local Function(Int) is onRefreshMsChanged: local Function(Int is _ms){};
	local StringListEmitter is tabTitlesEm: (initial: titles);
	local IntEmitter is selectedTabEm: (initial: 0);
	local StringListEmitter is refreshRateOptionsEm: (initial: rateLabels);
	local IntEmitter is refreshRateIndexEm: (initial: ShellCoordinator:indexForRate(target: RefreshRate:NORMAL_1S));
	local EnumEmitter of ThemePreset is themePresetEm: (initial: ThemePreset:LIGHT);
	local TextEmitter is themeLabelEm: (initial: 'Light');
	local BoolEmitter is aboutOpenEm: (initial: false);

	local held Function of Int is indexForRateMs(Int is targetMs){
		if { targetMs == RefreshRate:FAST_200:value() } then { return 0; }
		if { targetMs == RefreshRate:FAST_500:value() } then { return 1; }
		if { targetMs == RefreshRate:SLOW_2S:value() } then { return 3; }
		if { targetMs == RefreshRate:SLOW_5S:value() } then { return 4; }
		if { targetMs == RefreshRate:SLOW_10S:value() } then { return 5; }
		return 2;
	}

	local held Function of Int is indexForRate(RefreshRate is target){
		return ShellCoordinator:indexForRateMs(targetMs: target:value());
	}

	## Initializes [ShellCoordinator] with [store] and optional [onRefreshMsChanged] callback.
	replace Function is init(
		ISettingsStore is store,
		Function(Int) is onRefreshMsChanged: local Function(Int is _ms){}
	){
		:store: store;
		:onRefreshMsChanged: onRefreshMsChanged;
		applyThemeState(preset: store:loadThemePreset());
		local Int is savedRate: store:loadRefreshRateMs();
		refreshRateIndexEm:emit(value: ShellCoordinator:indexForRateMs(targetMs: savedRate));
		local Int is savedTab: store:loadSelectedTab();
		if { savedTab >= 0 && savedTab < titles:length() } then {
			selectedTabEm:emit(value: savedTab);
		}
	}

	local Function is applyThemeState(ThemePreset is preset){
		local Boolean is isDark: preset == ThemePreset:DARK;
		themePresetEm:emit(value: preset);
		themeLabelEm:emit(value: if({ isDark }, { 'Dark' }, { 'Light' }));
	}

	replace Function of StringListEmitter is tabTitles(){ tabTitlesEm }
	replace Function of IntEmitter is selectedTab(){ selectedTabEm }
	replace Function of StringListEmitter is refreshRateOptions(){ refreshRateOptionsEm }
	replace Function of IntEmitter is refreshRateIndex(){ refreshRateIndexEm }

	replace Function of Int is refreshRateMs(){
		rateValuesMs:get(index: refreshRateIndexEm:current(), default: RefreshRate:NORMAL_1S:value())
	}

	replace Function of EnumEmitter of ThemePreset is themePreset(){ themePresetEm }
	replace Function of TextEmitter is themeLabel(){ themeLabelEm }
	replace Function of BoolEmitter is aboutOpen(){ aboutOpenEm }

	replace Function is onTabChange(Int is idx){
		if { idx < 0 || idx >= titles:length() } then { return; }
		selectedTabEm:emit(value: idx);
		store:saveSelectedTab(index: idx);
	}

	replace Function is onRefreshRateChange(Int is idx){
		if { idx < 0 || idx >= rateValuesMs:length() } then { return; }
		refreshRateIndexEm:emit(value: idx);
		local Int is ms: rateValuesMs:get(index: idx, default: RefreshRate:NORMAL_1S:value());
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
