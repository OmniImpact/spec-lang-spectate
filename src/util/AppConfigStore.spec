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

	local Function is saveKey(String is key, String is val){
		local Map of Any is obj: cfg:loadMap();
		obj:set(key: key, value: val);
		cfg:saveMap(obj: obj);
	}

	## Loads the saved [ThemePreset], defaulting to `ThemePreset:LIGHT`.
	replace Function of ThemePreset is loadThemePreset(){
		local Map of Any is obj: cfg:loadMap();
		local String is raw: obj:getString(key: AppConfigStore:KEY_THEME, default: AppConfigStore:VAL_LIGHT);
		if { raw == AppConfigStore:VAL_DARK } then { return ThemePreset:DARK; }
		return ThemePreset:LIGHT;
	}

	## Persists [preset] to `settings.json` while preserving other keys.
	replace Function is saveThemePreset(ThemePreset is preset){
		local String is val: if({ preset == ThemePreset:DARK }, { AppConfigStore:VAL_DARK }, { AppConfigStore:VAL_LIGHT });
		saveKey(key: AppConfigStore:KEY_THEME, val: val);
	}

	## Loads the saved refresh interval in milliseconds, defaulting to `1000`.
	replace Function of Int is loadRefreshRateMs(){
		return cfg:loadMap():getInt(key: AppConfigStore:KEY_REFRESH_MS, default: 1000);
	}

	## Persists the refresh interval [ms].
	replace Function is saveRefreshRateMs(Int is ms){
		saveKey(key: AppConfigStore:KEY_REFRESH_MS, val: "{{ms}}");
	}

	## Loads the saved chart history window length in seconds, defaulting to `30`.
	replace Function of Int is loadChartWindowSec(){
		return cfg:loadMap():getInt(key: AppConfigStore:KEY_WINDOW_SEC, default: 30);
	}

	## Persists the chart history window length [seconds].
	replace Function is saveChartWindowSec(Int is seconds){
		saveKey(key: AppConfigStore:KEY_WINDOW_SEC, val: "{{seconds}}");
	}

	## Loads whether the per-core CPU bar chart is shown, defaulting to `false`.
	replace Function of Boolean is loadShowCoreBars(){
		return cfg:loadMap():getBool(key: AppConfigStore:KEY_CORE_BARS, default: false);
	}

	## Persists whether the per-core CPU bar chart is [shown].
	replace Function is saveShowCoreBars(Boolean is shown){
		saveKey(key: AppConfigStore:KEY_CORE_BARS, val: if({ shown }, { 'true' }, { 'false' }));
	}

	## Loads whether the CPU temperature arc gauge is shown, defaulting to `false`.
	replace Function of Boolean is loadShowCpuTemp(){
		return cfg:loadMap():getBool(key: AppConfigStore:KEY_CPU_TEMP, default: false);
	}

	## Persists whether the CPU temperature arc gauge is [shown].
	replace Function is saveShowCpuTemp(Boolean is shown){
		saveKey(key: AppConfigStore:KEY_CPU_TEMP, val: if({ shown }, { 'true' }, { 'false' }));
	}

	## Loads whether CPU temperature is displayed in Fahrenheit, defaulting to `false`.
	replace Function of Boolean is loadTempUnitF(){
		return cfg:loadMap():getBool(key: AppConfigStore:KEY_TEMP_UNIT_F, default: false);
	}

	## Persists whether CPU temperature is displayed in Fahrenheit ([useF]).
	replace Function is saveTempUnitF(Boolean is useF){
		saveKey(key: AppConfigStore:KEY_TEMP_UNIT_F, val: if({ useF }, { 'true' }, { 'false' }));
	}

	## Loads the saved selected tab index, defaulting to `0`.
	replace Function of Int is loadSelectedTab(){
		return cfg:loadMap():getInt(key: AppConfigStore:KEY_SELECTED_TAB, default: 0);
	}

	## Persists the selected tab [index].
	replace Function is saveSelectedTab(Int is index){
		saveKey(key: AppConfigStore:KEY_SELECTED_TAB, val: "{{index}}");
	}
}
