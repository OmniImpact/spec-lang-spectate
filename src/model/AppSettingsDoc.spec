#! Package specLangSpectate:model
#! Typed JSON settings document persisted by [AppConfigStore].

## Typed `settings.json` schema serialized via [JsonMapper] without untyped maps.
Class of JsonModel is AppSettingsDoc{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'data', JsonModel]
	];

	## Theme preset token (`'light'` or `'dark'`).
	String is theme: 'light';
	## Refresh interval in milliseconds.
	Int is refreshRateMs: 1000;
	## Activity Monitor chart history window in seconds.
	Int is chartWindowSec: 30;
	## Whether per-core CPU bar chart is visible.
	Boolean is showCoreBars: false;
	## Whether CPU temperature arc gauge is visible.
	Boolean is showCpuTemp: false;
	## Whether CPU temperature uses Fahrenheit (`true`) or Celsius (`false`).
	Boolean is tempUnitF: false;
	## Whether Swap usage arc gauge is visible.
	Boolean is showSwap: false;
	## Selected top-level tab index (`0..4`).
	Int is selectedTab: 2;
}
