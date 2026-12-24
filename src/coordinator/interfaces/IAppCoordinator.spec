#! Package specLangSpectate:coordinator:interfaces
#! Capability contract driving [AppView] for spec-lang-spectate.

## Coordinator interface for [AppView].
Interface is IAppCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['base', 'signal', [BoolEmitter, EnumEmitter, IntEmitter, StringListEmitter, TextEmitter]]
	];

	## Emits the ordered titles for the top-level tabs.
	Function of StringListEmitter is tabTitles();

	## Emits the index of the currently selected tab.
	Function of IntEmitter is selectedTab();

	## Emits the status text displayed in the bottom bar.
	Function of TextEmitter is statusText();

	## Emits the active [ThemePreset] (`LIGHT` or `DARK`).
	Function of EnumEmitter of ThemePreset is themePreset();

	## Emits the label shown on the theme toggle button.
	Function of TextEmitter is themeLabel();

	## Emits the SVG source shown on the theme toggle button.
	Function of TextEmitter is themeIconSvg();

	## Emits the SVG source shown on the About button.
	Function of TextEmitter is aboutIconSvg();

	## Emits the SVG source for the application icon.
	Function of TextEmitter is appIconSvg();

	## Emits whether the About dialog is open.
	Function of BoolEmitter is aboutOpen();

	## Handles tab selection changes to [idx].
	Function is onTabChange(Int is idx);

	## Toggles between light and dark theme presets and persists the choice.
	Function is toggleTheme();

	## Opens the About dialog.
	Function is openAbout();

	## Closes the About dialog.
	Function is closeAbout();
}
