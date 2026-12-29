#! Package specLangSpectate:util
#! Typed JSON [IShellSettingsStore] and [IActivitySettingsStore] adapter using [AppConfig] and [JsonMapper].

## Persists Spectate preferences under the user's app config directory as a typed [AppSettingsDoc].
Class of IShellSettingsStore, IActivitySettingsStore is AppConfigStore{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'data', [AppConfig, JsonMapOptions, JsonMapper]],
		['specLangSpectate', 'coordinator', 'interfaces', [IActivitySettingsStore, IShellSettingsStore]],
		['specLangSpectate', 'model', [AppSettingsDoc, AppTheme]]
	];

	## Serialized value representing `AppTheme:LIGHT`.
	held String is VAL_LIGHT: 'light';
	## Serialized value representing `AppTheme:DARK`.
	held String is VAL_DARK: 'dark';

	local AppConfig is cfg: (appName: 'spectate', fileName: 'settings.json');

	local Function of AppSettingsDoc is loadDoc(){
		local AppSettingsDoc is doc: ();
		local String is raw: cfg:loadText();
		if { raw == '' } then { return doc; }
		JsonMapper():deserializeInto(text: raw, target: doc, options: JsonMapOptions(strict: false)) as Void;
		return doc;
	}

	local Function is saveDoc(AppSettingsDoc is doc){
		cfg:saveText(content: JsonMapper():serialize(source: doc));
	}

	## Loads the saved [AppTheme], defaulting to `AppTheme:LIGHT`.
	replace Function of AppTheme is loadTheme(){
		if { loadDoc():theme == AppConfigStore:VAL_DARK } then { return AppTheme:DARK; }
		return AppTheme:LIGHT;
	}

	## Persists [theme] to `settings.json` while preserving other fields.
	replace Function is saveTheme(AppTheme is theme){
		local AppSettingsDoc is doc: loadDoc();
		doc:theme: if { theme == AppTheme:DARK } then { AppConfigStore:VAL_DARK } else { AppConfigStore:VAL_LIGHT };
		saveDoc(doc: doc);
	}

	## Loads the saved refresh interval in milliseconds, defaulting to `1000`.
	replace Function of Int is loadRefreshRateMs(){
		return loadDoc():refreshRateMs;
	}

	## Persists the refresh interval [ms].
	replace Function is saveRefreshRateMs(Int is ms){
		local AppSettingsDoc is doc: loadDoc();
		doc:refreshRateMs: ms;
		saveDoc(doc: doc);
	}

	## Loads the saved chart history window length in seconds, defaulting to `30`.
	replace Function of Int is loadChartWindowSec(){
		return loadDoc():chartWindowSec;
	}

	## Persists the chart history window length [seconds].
	replace Function is saveChartWindowSec(Int is seconds){
		local AppSettingsDoc is doc: loadDoc();
		doc:chartWindowSec: seconds;
		saveDoc(doc: doc);
	}

	## Loads whether the per-core CPU bar chart is shown, defaulting to `false`.
	replace Function of Boolean is loadShowCoreBars(){
		return loadDoc():showCoreBars;
	}

	## Persists whether the per-core CPU bar chart is [shown].
	replace Function is saveShowCoreBars(Boolean is shown){
		local AppSettingsDoc is doc: loadDoc();
		doc:showCoreBars: shown;
		saveDoc(doc: doc);
	}

	## Loads whether the CPU temperature arc gauge is shown, defaulting to `false`.
	replace Function of Boolean is loadShowCpuTemp(){
		return loadDoc():showCpuTemp;
	}

	## Persists whether the CPU temperature arc gauge is [shown].
	replace Function is saveShowCpuTemp(Boolean is shown){
		local AppSettingsDoc is doc: loadDoc();
		doc:showCpuTemp: shown;
		saveDoc(doc: doc);
	}

	## Loads whether CPU temperature is displayed in Fahrenheit, defaulting to `false`.
	replace Function of Boolean is loadTempUnitF(){
		return loadDoc():tempUnitF;
	}

	## Persists whether CPU temperature is displayed in Fahrenheit ([useF]).
	replace Function is saveTempUnitF(Boolean is useF){
		local AppSettingsDoc is doc: loadDoc();
		doc:tempUnitF: useF;
		saveDoc(doc: doc);
	}

	## Loads whether the Swap usage arc gauge is shown, defaulting to `false`.
	replace Function of Boolean is loadShowSwap(){
		return loadDoc():showSwap;
	}

	## Persists whether the Swap usage arc gauge is [shown].
	replace Function is saveShowSwap(Boolean is shown){
		local AppSettingsDoc is doc: loadDoc();
		doc:showSwap: shown;
		saveDoc(doc: doc);
	}

	## Loads the saved selected tab index, defaulting to `2` (Activity Monitor).
	replace Function of Int is loadSelectedTab(){
		return loadDoc():selectedTab;
	}

	## Persists the selected tab [index].
	replace Function is saveSelectedTab(Int is index){
		local AppSettingsDoc is doc: loadDoc();
		doc:selectedTab: index;
		saveDoc(doc: doc);
	}
}
