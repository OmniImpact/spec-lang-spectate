#! Package specLangSpectate:coordinator:interfaces
#! Outbound persistence port for application preferences.

## Narrow port for loading and saving application settings.
Interface is ISettingsStore{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset]
	];

	## Loads the saved [ThemePreset], defaulting to `ThemePreset:LIGHT`.
	Function of ThemePreset is loadThemePreset();

	## Persists the selected [ThemePreset].
	Function is saveThemePreset(ThemePreset is preset);

	## Loads the saved refresh interval in milliseconds, defaulting to `1000`.
	Function of Int is loadRefreshRateMs();

	## Persists the selected refresh interval [ms].
	Function is saveRefreshRateMs(Int is ms);

	## Loads the saved chart history window length in seconds, defaulting to `30`.
	Function of Int is loadChartWindowSec();

	## Persists the selected chart history window length [seconds].
	Function is saveChartWindowSec(Int is seconds);

	## Loads whether the per-core CPU bar chart is shown, defaulting to `false`.
	Function of Boolean is loadShowCoreBars();

	## Persists whether the per-core CPU bar chart is [shown].
	Function is saveShowCoreBars(Boolean is shown);

	## Loads whether the CPU temperature arc gauge is shown, defaulting to `false`.
	Function of Boolean is loadShowCpuTemp();

	## Persists whether the CPU temperature arc gauge is [shown].
	Function is saveShowCpuTemp(Boolean is shown);

	## Loads whether CPU temperature is displayed in Fahrenheit, defaulting to `false` (Celsius).
	Function of Boolean is loadTempUnitF();

	## Persists whether CPU temperature is displayed in Fahrenheit ([useF]).
	Function is saveTempUnitF(Boolean is useF);

	## Loads the saved selected tab index, defaulting to `0`.
	Function of Int is loadSelectedTab();

	## Persists the selected tab [index].
	Function is saveSelectedTab(Int is index);
}
