#! Package specLangSpectate:coordinator:interfaces
#! Narrow shell capability contract (tabs, refresh rate, theme, About dialog).

## Drives top-level tabs, bottom status bar controls, theme, and About dialog.
Interface is IShellCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['base', 'signal', [BoolEmitter, EnumEmitter, IntEmitter, StringListEmitter, TextEmitter]]
	];

	## Emits the ordered titles for the top-level tabs.
	Function of StringListEmitter is tabTitles();

	## Emits the index of the currently selected tab.
	Function of IntEmitter is selectedTab();

	## Emits the ordered labels for the refresh-rate dropdown.
	Function of StringListEmitter is refreshRateOptions();

	## Emits the selected index in [refreshRateOptions].
	Function of IntEmitter is refreshRateIndex();

	## Returns the active refresh interval in milliseconds.
	Function of Int is refreshRateMs();

	## Emits the active [ThemePreset] (`LIGHT` or `DARK`).
	Function of EnumEmitter of ThemePreset is themePreset();

	## Emits the label shown on the theme toggle button.
	Function of TextEmitter is themeLabel();

	## Emits `true` when the active theme is dark.
	Function of BoolEmitter is isDarkTheme();

	## Emits `true` when the active theme is light.
	Function of BoolEmitter is isLightTheme();

	## Emits whether the About dialog is open.
	Function of BoolEmitter is aboutOpen();

	## Handles tab selection changes to [idx].
	Function is onTabChange(Int is idx);

	## Handles refresh-rate dropdown changes to [idx].
	Function is onRefreshRateChange(Int is idx);

	## Toggles between light and dark theme presets and persists the choice.
	Function is toggleTheme();

	## Opens the About dialog.
	Function is openAbout();

	## Closes the About dialog.
	Function is closeAbout();
}
