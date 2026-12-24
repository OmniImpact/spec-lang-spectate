#! Package specLangSpectate:util
#! JSON-backed [ISettingsStore] adapter using [AppConfig].

## Persists Spectate preferences under the user's app config directory.
Class of ISettingsStore is AppConfigStore{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'data', AppConfig],
		['base', 'fabric', ThemePreset],
		['base', 'struct', Map],
		['specLangSpectate', 'coordinator', 'interfaces', ISettingsStore]
	];

	held String is KEY_THEME: 'theme';
	held String is KEY_REFRESH_MS: 'refreshRateMs';
	held String is KEY_WINDOW_SEC: 'chartWindowSec';
	held String is KEY_CORE_BARS: 'showCoreBars';
	held String is KEY_CPU_TEMP: 'showCpuTemp';
	held String is KEY_TEMP_UNIT_F: 'tempUnitF';
	held String is KEY_SELECTED_TAB: 'selectedTab';
	held String is VAL_LIGHT: 'light';
	held String is VAL_DARK: 'dark';

	local AppConfig is cfg: (appName: 'spectate', fileName: 'settings.json');

	## Loads the saved [ThemePreset], defaulting to `ThemePreset:LIGHT`.
	replace Function of ThemePreset is loadThemePreset(){
		local Map of Any is obj: cfg:loadMap();
		local String is raw: obj:getString(key: AppConfigStore:KEY_THEME, default: AppConfigStore:VAL_LIGHT);
		if { raw == AppConfigStore:VAL_DARK } then { return ThemePreset:DARK; }
		return ThemePreset:LIGHT;
	}

	## Persists [preset] to `settings.json` while preserving other keys.
	replace Function is saveThemePreset(ThemePreset is preset){
		local Map of Any is obj: cfg:loadMap();
		local String is val: if({ preset == ThemePreset:DARK }, { AppConfigStore:VAL_DARK }, { AppConfigStore:VAL_LIGHT });
		obj:set(key: AppConfigStore:KEY_THEME, value: val);
		cfg:saveMap(obj: obj);
	}

	replace Function of Int is loadRefreshRateMs(){
		return cfg:loadMap():getInt(key: AppConfigStore:KEY_REFRESH_MS, default: 1000);
	}

	replace Function is saveRefreshRateMs(Int is ms){
		local Map of Any is obj: cfg:loadMap();
		obj:set(key: AppConfigStore:KEY_REFRESH_MS, value: "{{ms}}");
		cfg:saveMap(obj: obj);
	}

	replace Function of Int is loadChartWindowSec(){
		return cfg:loadMap():getInt(key: AppConfigStore:KEY_WINDOW_SEC, default: 30);
	}

	replace Function is saveChartWindowSec(Int is seconds){
		local Map of Any is obj: cfg:loadMap();
		obj:set(key: AppConfigStore:KEY_WINDOW_SEC, value: "{{seconds}}");
		cfg:saveMap(obj: obj);
	}

	replace Function of Boolean is loadShowCoreBars(){
		return cfg:loadMap():getBool(key: AppConfigStore:KEY_CORE_BARS, default: false);
	}

	replace Function is saveShowCoreBars(Boolean is shown){
		local Map of Any is obj: cfg:loadMap();
		obj:set(key: AppConfigStore:KEY_CORE_BARS, value: if({ shown }, { 'true' }, { 'false' }));
		cfg:saveMap(obj: obj);
	}

	replace Function of Boolean is loadShowCpuTemp(){
		return cfg:loadMap():getBool(key: AppConfigStore:KEY_CPU_TEMP, default: false);
	}

	replace Function is saveShowCpuTemp(Boolean is shown){
		local Map of Any is obj: cfg:loadMap();
		obj:set(key: AppConfigStore:KEY_CPU_TEMP, value: if({ shown }, { 'true' }, { 'false' }));
		cfg:saveMap(obj: obj);
	}

	replace Function of Boolean is loadTempUnitF(){
		return cfg:loadMap():getBool(key: AppConfigStore:KEY_TEMP_UNIT_F, default: false);
	}

	replace Function is saveTempUnitF(Boolean is useF){
		local Map of Any is obj: cfg:loadMap();
		obj:set(key: AppConfigStore:KEY_TEMP_UNIT_F, value: if({ useF }, { 'true' }, { 'false' }));
		cfg:saveMap(obj: obj);
	}

	replace Function of Int is loadSelectedTab(){
		return cfg:loadMap():getInt(key: AppConfigStore:KEY_SELECTED_TAB, default: 0);
	}

	replace Function is saveSelectedTab(Int is index){
		local Map of Any is obj: cfg:loadMap();
		obj:set(key: AppConfigStore:KEY_SELECTED_TAB, value: "{{index}}");
		cfg:saveMap(obj: obj);
	}
}
