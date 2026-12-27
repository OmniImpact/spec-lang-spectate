#! Package specLangSpectate:adapter
#! Maps domain [AppTheme] values to `base:fabric:ThemePreset`.

## Pure boundary mapper decoupling [AppTheme] from `base:fabric:ThemePreset`.
Class is ThemeMapper{
	replace [String] is namespace: ['specLangSpectate', 'adapter'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['specLangSpectate', 'model', AppTheme]
	];

	## Maps a domain [AppTheme] to its corresponding [ThemePreset].
	##
	## @param theme: Domain theme enum value.
	## @return: Framework [ThemePreset] (`LIGHT` or `DARK`).
	held Function of ThemePreset is toPreset(AppTheme is theme){
		return match(on: theme, when: [
			AppTheme:LIGHT: { ThemePreset:LIGHT },
			AppTheme:DARK:  { ThemePreset:DARK }
		]);
	}
}
