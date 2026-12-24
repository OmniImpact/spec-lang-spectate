#! Package specLangSpectate:coordinator:interfaces
#! Persistence port for shell-level Spectate preferences (theme, refresh rate, selected tab).

## Narrow settings contract consumed by shell coordination.
Interface is IShellSettingsStore{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset]
	];

	## Loads the persisted [ThemePreset], falling back to `ThemePreset:LIGHT`.
	##
	## @return: Persisted [ThemePreset], or `ThemePreset:LIGHT` if unset.
	Function of ThemePreset is loadThemePreset();

	## Persists [preset] so it is restored on next launch.
	##
	## @param preset: Theme preset to persist.
	Function is saveThemePreset(ThemePreset is preset);

	## Loads the persisted refresh interval in milliseconds, falling back to `1000`.
	##
	## @return: Refresh interval in milliseconds.
	Function of Int is loadRefreshRateMs();

	## Persists the refresh interval [ms] in milliseconds.
	##
	## @param ms: Refresh interval in milliseconds.
	Function is saveRefreshRateMs(Int is ms);

	## Loads the persisted selected tab index, falling back to `2` (Activity Monitor).
	##
	## @return: Zero-based tab index.
	Function of Int is loadSelectedTab();

	## Persists the selected tab [index].
	##
	## @param index: Zero-based tab index.
	Function is saveSelectedTab(Int is index);
}
