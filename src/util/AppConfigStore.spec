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
	held String is VAL_LIGHT: 'light';
	held String is VAL_DARK: 'dark';

	local AppConfig is cfg: (appName: 'spectate', fileName: 'settings.json');

	## Loads the saved [ThemePreset], defaulting to `ThemePreset:LIGHT`.
	replace Function of ThemePreset is loadThemePreset(){
		local Map of Any is obj: cfg:loadMap();
		local String is raw: obj:getString(key: AppConfigStore:KEY_THEME, default: AppConfigStore:VAL_LIGHT);
		if { raw == AppConfigStore:VAL_DARK } then { return ThemePreset:DARK; }
		return ThemePreset:LIGHT;
	}

	## Persists [preset] to `settings.json` while preserving other keys.
	replace Function is saveThemePreset(ThemePreset is preset){
		local Map of Any is obj: cfg:loadMap();
		local String is val: if({ preset == ThemePreset:DARK }, { AppConfigStore:VAL_DARK }, { AppConfigStore:VAL_LIGHT });
		obj:set(key: AppConfigStore:KEY_THEME, value: val);
		cfg:saveMap(obj: obj);
	}
}
