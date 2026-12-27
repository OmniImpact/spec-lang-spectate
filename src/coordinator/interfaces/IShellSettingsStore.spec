#! Package specLangSpectate:coordinator:interfaces
#! Persistence port for shell-level Spectate preferences (theme, refresh rate, selected tab).

## Narrow settings contract consumed by shell coordination.
Interface is IShellSettingsStore{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['specLangSpectate', 'model', AppTheme]
	];

	## Loads the persisted [AppTheme], falling back to `AppTheme:LIGHT`.
	Function of AppTheme is loadTheme();

	## Persists [theme] so it is restored on next launch.
	Function is saveTheme(AppTheme is theme);

	## Loads the persisted refresh interval in milliseconds, falling back to `1000`.
	Function of Int is loadRefreshRateMs();

	## Persists the refresh interval [ms] in milliseconds.
	Function is saveRefreshRateMs(Int is ms);

	## Loads the persisted selected tab index, falling back to `2` (Activity Monitor).
	Function of Int is loadSelectedTab();

	## Persists the selected tab [index].
	Function is saveSelectedTab(Int is index);
}
