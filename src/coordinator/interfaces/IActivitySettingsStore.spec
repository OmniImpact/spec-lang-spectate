#! Package specLangSpectate:coordinator:interfaces
#! Persistence port for Activity Monitor preferences (history window, core bars, temperature gauge).

## Narrow settings contract consumed by Activity Monitor coordination.
Interface is IActivitySettingsStore{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	## Loads the persisted chart history window length in seconds, falling back to `30`.
	##
	## @return: Chart history window length in seconds.
	Function of Int is loadChartWindowSec();

	## Persists the chart history window length [seconds].
	##
	## @param seconds: Chart history window length in seconds.
	Function is saveChartWindowSec(Int is seconds);

	## Loads whether the per-core CPU bar chart is shown, falling back to `false`.
	##
	## @return: `true` if per-core CPU bars should be visible.
	Function of Boolean is loadShowCoreBars();

	## Persists whether the per-core CPU bar chart is [shown].
	##
	## @param shown: Visibility state to persist.
	Function is saveShowCoreBars(Boolean is shown);

	## Loads whether the CPU temperature arc gauge is shown, falling back to `false`.
	##
	## @return: `true` if the CPU temperature gauge should be visible.
	Function of Boolean is loadShowCpuTemp();

	## Persists whether the CPU temperature arc gauge is [shown].
	##
	## @param shown: Visibility state to persist.
	Function is saveShowCpuTemp(Boolean is shown);

	## Loads whether CPU temperature is displayed in Fahrenheit, falling back to `false` (Celsius).
	##
	## @return: `true` for Fahrenheit, `false` for Celsius.
	Function of Boolean is loadTempUnitF();

	## Persists whether CPU temperature is displayed in Fahrenheit ([useF]).
	##
	## @param useF: `true` for Fahrenheit, `false` for Celsius.
	Function is saveTempUnitF(Boolean is useF);

	## Loads whether the Swap usage arc gauge is shown, defaulting to `false`.
	##
	## @return: `true` if the Swap gauge should be visible.
	Function of Boolean is loadShowSwap();

	## Persists whether the Swap usage arc gauge is [shown].
	##
	## @param shown: Visibility state to persist.
	Function is saveShowSwap(Boolean is shown);
}
