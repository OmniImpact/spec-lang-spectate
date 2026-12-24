#! Package specLangSpectate:util
#! JSON-backed [IShellSettingsStore] and [IActivitySettingsStore] adapter using [AppConfig].

## Persists Spectate preferences under the user's app config directory as JSON.
Class of IShellSettingsStore, IActivitySettingsStore is AppConfigStore{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'data', AppConfig],
		['base', 'fabric', ThemePreset],
		['base', 'struct', Map],
		['specLangSpectate', 'coordinator', 'interfaces', [IActivitySettingsStore, IShellSettingsStore]]
	];

	## JSON key for the active theme preset (`'light'` or `'dark'`).
	held String is KEY_THEME: 'theme';
	## JSON key for the refresh interval in milliseconds.
	held String is KEY_REFRESH_MS: 'refreshRateMs';
	## JSON key for the Activity Monitor chart history window in seconds.
	held String is KEY_WINDOW_SEC: 'chartWindowSec';
	## JSON key for per-core CPU bar visibility.
	held String is KEY_CORE_BARS: 'showCoreBars';
	## JSON key for CPU temperature gauge visibility.
	held String is KEY_CPU_TEMP: 'showCpuTemp';
	## JSON key for CPU temperature unit (`true` = Fahrenheit, `false` = Celsius).
	held String is KEY_TEMP_UNIT_F: 'tempUnitF';
	## JSON key for Swap usage gauge visibility.
	held String is KEY_SWAP: 'showSwap';
	## JSON key for the selected top-level tab index.
	held String is KEY_SELECTED_TAB: 'selectedTab';
	## Serialized value representing `ThemePreset:LIGHT`.
	held String is VAL_LIGHT: 'light';
	## Serialized value representing `ThemePreset:DARK`.
	held String is VAL_DARK: 'dark';

	local AppConfig is cfg: (appName: 'spectate', fileName: 'settings.json');

	local Function is saveKey(String is key, String is val){
		local Map of Any is obj: cfg:loadMap();
		obj:set(key: key, value: val);
		cfg:saveMap(obj: obj);
	}

	## Loads the saved [ThemePreset], defaulting to `ThemePreset:LIGHT`.
	##
	## @return: Persisted [ThemePreset], or `ThemePreset:LIGHT` if unset.
	replace Function of ThemePreset is loadThemePreset(){
		local Map of Any is obj: cfg:loadMap();
		local String is raw: obj:getString(key: AppConfigStore:KEY_THEME, default: AppConfigStore:VAL_LIGHT);
		if { raw == AppConfigStore:VAL_DARK } then { return ThemePreset:DARK; }
		return ThemePreset:LIGHT;
	}

	## Persists [preset] to `settings.json` while preserving other keys.
	##
	## @param preset: Theme preset to persist.
	replace Function is saveThemePreset(ThemePreset is preset){
		local String is val: if { preset == ThemePreset:DARK } then { AppConfigStore:VAL_DARK } else { AppConfigStore:VAL_LIGHT };
		saveKey(key: AppConfigStore:KEY_THEME, val: val);
	}

	## Loads the saved refresh interval in milliseconds, defaulting to `1000`.
	##
	## @return: Refresh interval in milliseconds.
	replace Function of Int is loadRefreshRateMs(){
		return cfg:loadMap():getInt(key: AppConfigStore:KEY_REFRESH_MS, default: 1000);
	}

	## Persists the refresh interval [ms].
	##
	## @param ms: Refresh interval in milliseconds.
	replace Function is saveRefreshRateMs(Int is ms){
		saveKey(key: AppConfigStore:KEY_REFRESH_MS, val: "{{ms}}");
	}

	## Loads the saved chart history window length in seconds, defaulting to `30`.
	##
	## @return: Chart history window length in seconds.
	replace Function of Int is loadChartWindowSec(){
		return cfg:loadMap():getInt(key: AppConfigStore:KEY_WINDOW_SEC, default: 30);
	}

	## Persists the chart history window length [seconds].
	##
	## @param seconds: Chart history window length in seconds.
	replace Function is saveChartWindowSec(Int is seconds){
		saveKey(key: AppConfigStore:KEY_WINDOW_SEC, val: "{{seconds}}");
	}

	## Loads whether the per-core CPU bar chart is shown, defaulting to `false`.
	##
	## @return: `true` if per-core CPU bars should be visible.
	replace Function of Boolean is loadShowCoreBars(){
		return cfg:loadMap():getBool(key: AppConfigStore:KEY_CORE_BARS, default: false);
	}

	## Persists whether the per-core CPU bar chart is [shown].
	##
	## @param shown: Visibility state to persist.
	replace Function is saveShowCoreBars(Boolean is shown){
		saveKey(key: AppConfigStore:KEY_CORE_BARS, val: if { shown } then { 'true' } else { 'false' });
	}

	## Loads whether the CPU temperature arc gauge is shown, defaulting to `false`.
	##
	## @return: `true` if the CPU temperature gauge should be visible.
	replace Function of Boolean is loadShowCpuTemp(){
		return cfg:loadMap():getBool(key: AppConfigStore:KEY_CPU_TEMP, default: false);
	}

	## Persists whether the CPU temperature arc gauge is [shown].
	##
	## @param shown: Visibility state to persist.
	replace Function is saveShowCpuTemp(Boolean is shown){
		saveKey(key: AppConfigStore:KEY_CPU_TEMP, val: if { shown } then { 'true' } else { 'false' });
	}

	## Loads whether CPU temperature is displayed in Fahrenheit, defaulting to `false`.
	##
	## @return: `true` for Fahrenheit, `false` for Celsius.
	replace Function of Boolean is loadTempUnitF(){
		return cfg:loadMap():getBool(key: AppConfigStore:KEY_TEMP_UNIT_F, default: false);
	}

	## Persists whether CPU temperature is displayed in Fahrenheit ([useF]).
	##
	## @param useF: `true` for Fahrenheit, `false` for Celsius.
	replace Function is saveTempUnitF(Boolean is useF){
		saveKey(key: AppConfigStore:KEY_TEMP_UNIT_F, val: if { useF } then { 'true' } else { 'false' });
	}

	## Loads whether the Swap usage arc gauge is shown, defaulting to `false`.
	##
	## @return: `true` if the Swap gauge should be visible.
	replace Function of Boolean is loadShowSwap(){
		return cfg:loadMap():getBool(key: AppConfigStore:KEY_SWAP, default: false);
	}

	## Persists whether the Swap usage arc gauge is [shown].
	##
	## @param shown: Visibility state to persist.
	replace Function is saveShowSwap(Boolean is shown){
		saveKey(key: AppConfigStore:KEY_SWAP, val: if { shown } then { 'true' } else { 'false' });
	}

	## Loads the saved selected tab index, defaulting to `2` (Activity Monitor).
	##
	## @return: Zero-based tab index.
	replace Function of Int is loadSelectedTab(){
		return cfg:loadMap():getInt(key: AppConfigStore:KEY_SELECTED_TAB, default: 2);
	}

	## Persists the selected tab [index].
	##
	## @param index: Zero-based tab index.
	replace Function is saveSelectedTab(Int is index){
		saveKey(key: AppConfigStore:KEY_SELECTED_TAB, val: "{{index}}");
	}
}
