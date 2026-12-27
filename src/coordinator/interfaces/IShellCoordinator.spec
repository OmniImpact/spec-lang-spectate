#! Package specLangSpectate:coordinator:interfaces
#! Narrow shell capability contract (tabs, refresh rate, theme, About dialog).

## Drives top-level tabs, bottom status bar controls, theme, and About dialog.
Interface is IShellCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, EnumEmitter, IntEmitter, StringListEmitter, TextEmitter]],
		['specLangSpectate', 'model', AppTheme]
	];

	## Emits the ordered titles for the top-level tabs.
	StringListEmitter is tabTitles;

	## Emits the index of the currently selected tab.
	IntEmitter is selectedTab;

	## Emits the ordered labels for the refresh-rate dropdown.
	StringListEmitter is refreshRateOptions;

	## Emits the selected index in [refreshRateOptions].
	IntEmitter is refreshRateIndex;

	## Returns the active refresh interval in milliseconds.
	Function of Int is refreshRateMs();

	## Emits the active [AppTheme] (`LIGHT` or `DARK`).
	EnumEmitter of AppTheme is theme;

	## Emits the label shown on the theme toggle button (`'Light'` or `'Dark'`).
	TextEmitter is themeLabel;

	## Emits the active theme icon SVG markup (sun or moon).
	TextEmitter is themeIcon;

	## Emits whether the About dialog is open.
	BoolEmitter is aboutOpen;

	## Emits context-sensitive keyboard shortcut hints for the currently active tab.
	TextEmitter is shortcutHint;

	## Returns the pre-loaded SVG markup for the About button icon.
	Function of String is aboutIcon();

	## Returns the pre-loaded SVG markup for the refresh-rate clock icon.
	Function of String is refreshIcon();

	## Handles tab selection changes to [idx].
	Function is onTabChange(Int is idx);

	## Handles refresh-rate dropdown changes to [idx].
	Function is onRefreshRateChange(Int is idx);

	## Toggles between light and dark themes and persists the choice.
	Function is toggleTheme();

	## Opens the About dialog.
	Function is openAbout();
}
