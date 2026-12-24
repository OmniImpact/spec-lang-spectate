#! Package specLangSpectate
#! Composition root for spec-lang-spectate.

## Launches the spec-lang-spectate GUI window.
Class is Main{
	replace [String] is namespace: ['specLangSpectate'];

	replace [[String]] is using: [
		['base', 'cli', Cli],
		['base', 'fabric', ThemePreset],
		['base', 'signal', SignalBag],
		['base', 'struct', Map],
		['base', 'suit', [SuitApp, Theme]],
		['specLangSpectate', 'coordinator', AppCoordinator],
		['specLangSpectate', 'util', [AppConfigStore, MonitorIcons]],
		['specLangSpectate', 'view', AppView]
	];

	replace Function is init(Map of String is args){
		Cli():parseOrExit();
		local String is appIconSvg: MonitorIcons:load(path: MonitorIcons:APP_ICON);
		local SuitApp is app: (width: 600, height: 750, title: 'Spectate System Monitor', iconSvg: appIconSvg, centerOnOpen: true);
		local AppCoordinator is coord: (
			store: AppConfigStore(),
			sunIconSvg: MonitorIcons:load(path: MonitorIcons:SUN),
			moonIconSvg: MonitorIcons:load(path: MonitorIcons:MOON),
			aboutIconSvg: MonitorIcons:load(path: MonitorIcons:ABOUT),
			appIconSvg: appIconSvg
		);
		local SignalBag is appBag: ();
		appBag:track(slot: 'theme', emitter: coord:themePreset(), collector: coord:themePreset():collect(
			onEmit: local Function(ThemePreset is preset){
				app:setTheme(theme: Theme:forPreset(preset: preset));
			}
		));
		app:setTheme(theme: Theme:forPreset(preset: coord:themePreset():current()));
		app:setRootView(view: AppView(coord: coord));
		app:run();
		appBag:clear();
	}
}
