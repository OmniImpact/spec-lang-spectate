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
}
