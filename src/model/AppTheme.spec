#! Package specLangSpectate:model
#! Domain theme enum decoupled from rendering framework presets.

## User-selected application theme preference.
Enum is AppTheme{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	LIGHT,
	DARK
}
