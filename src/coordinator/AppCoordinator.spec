#! Package specLangSpectate:coordinator
#! Coordinator managing state for spec-lang-spectate.

## Implementation of [IAppCoordinator].
Class of IAppCoordinator is AppCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['base', 'signal', [BoolEmitter, EnumEmitter, IntEmitter, StringListEmitter, TextEmitter]],
		['specLangSpectate', 'coordinator', 'interfaces', [IAppCoordinator, ISettingsStore]],
		['specLangSpectate', 'util', MonitorTab]
	];

	local [String] is titles: [
		MonitorTab:PROCESS_TREE:value(),
		MonitorTab:PROCESS_GRID:value(),
		MonitorTab:ACTIVITY_MONITOR:value(),
		MonitorTab:DISC_STATUS:value()
	];
	local ISettingsStore is store;
	local String is sunIconSvg: '';
	local String is moonIconSvg: '';
	local StringListEmitter is tabTitlesEm: (initial: titles);
	local IntEmitter is selectedTabEm: (initial: 0);
	local TextEmitter is statusEm: (initial: MonitorTab:PROCESS_TREE:value());
	local EnumEmitter of ThemePreset is themePresetEm: (initial: ThemePreset:LIGHT);
	local TextEmitter is themeLabelEm: (initial: 'Light');
	local TextEmitter is themeIconEm: (initial: '');
	local TextEmitter is aboutIconEm: (initial: '');
	local TextEmitter is appIconEm: (initial: '');
	local BoolEmitter is aboutOpenEm: (initial: false);

	## Initializes [AppCoordinator] with [store] and SVG icon sources.
	replace Function is init(
		ISettingsStore is store,
		String is sunIconSvg: '',
		String is moonIconSvg: '',
		String is aboutIconSvg: '',
		String is appIconSvg: ''
	){
		:store: store;
		:sunIconSvg: sunIconSvg;
		:moonIconSvg: moonIconSvg;
		aboutIconEm:emit(value: aboutIconSvg);
		appIconEm:emit(value: appIconSvg);
		applyThemeState(preset: store:loadThemePreset());
	}

	local Function is applyThemeState(ThemePreset is preset){
		local Boolean is isDark: preset == ThemePreset:DARK;
		themePresetEm:emit(value: preset);
		themeLabelEm:emit(value: if({ isDark }, { 'Dark' }, { 'Light' }));
		themeIconEm:emit(value: if({ isDark }, { moonIconSvg }, { sunIconSvg }));
	}

	replace Function of StringListEmitter is tabTitles(){ tabTitlesEm }

	replace Function of IntEmitter is selectedTab(){ selectedTabEm }

	replace Function of TextEmitter is statusText(){ statusEm }

	replace Function of EnumEmitter of ThemePreset is themePreset(){ themePresetEm }

	replace Function of TextEmitter is themeLabel(){ themeLabelEm }

	replace Function of TextEmitter is themeIconSvg(){ themeIconEm }

	replace Function of TextEmitter is aboutIconSvg(){ aboutIconEm }

	replace Function of TextEmitter is appIconSvg(){ appIconEm }

	replace Function of BoolEmitter is aboutOpen(){ aboutOpenEm }

	replace Function is onTabChange(Int is idx){
		if { idx < 0 || idx >= titles:length() } then { return; }
		selectedTabEm:emit(value: idx);
		statusEm:emit(value: titles:get(index: idx, default: ''));
	}

	replace Function is toggleTheme(){
		local ThemePreset is next: if({ themePresetEm:current() == ThemePreset:DARK }, { ThemePreset:LIGHT }, { ThemePreset:DARK });
		applyThemeState(preset: next);
		store:saveThemePreset(preset: next);
	}

	replace Function is openAbout(){
		aboutOpenEm:emit(value: true);
	}

	replace Function is closeAbout(){
		aboutOpenEm:emit(value: false);
	}
}
