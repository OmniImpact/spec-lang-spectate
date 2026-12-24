#! Package specLangSpectate:util
#! Refresh-rate presets for the system monitor.

## Supported monitor polling intervals in milliseconds.
Enum of Int is RefreshRate{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	FAST_200: 200,
	FAST_500: 500,
	NORMAL_1S: 1000,
	SLOW_2S: 2000,
	SLOW_5S: 5000,
	SLOW_10S: 10000
}
