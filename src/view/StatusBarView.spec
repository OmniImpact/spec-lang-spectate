#! Package specLangSpectate:view
#! Bottom application status bar (refresh rate, theme toggle, About).

## Builds the shared application footer bar bound to [IShellCoordinator].
Class is StatusBarView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['base', 'signal', [SignalBag, TextEmitter]],
		['base', 'stitch', [Bar, ImageSvg, SelectDropdown]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', Node],
		['specLangSpectate', 'coordinator', 'interfaces', IShellCoordinator],
		['specLangSpectate', 'util', MonitorIcons],
		['specLangSpectate', 'view', IconButton]
	];

	## Builds the bottom [Bar], tracking reactive theme icon updates in [bag].
	held Function of Node is build(IShellCoordinator is shell, SignalBag is bag){
		local String is sunSvg: MonitorIcons:load(path: MonitorIcons:SUN);
		local String is moonSvg: MonitorIcons:load(path: MonitorIcons:MOON);
		local String is aboutSvg: MonitorIcons:load(path: MonitorIcons:ABOUT);
		local String is refreshSvg: MonitorIcons:load(path: MonitorIcons:REFRESH_CLOCK);
		local TextEmitter is themeIconEm: (initial: if({ shell:themePreset():current() == ThemePreset:DARK }, { moonSvg }, { sunSvg }));
		bag:track(slot: 'themeIcon', emitter: shell:themePreset(), collector: shell:themePreset():collect(
			onEmit: local Function(ThemePreset is preset){
				themeIconEm:emit(value: if({ preset == ThemePreset:DARK }, { moonSvg }, { sunSvg }));
			}
		));
		local Node is themeBtn: IconButton:make(
			svg: themeIconEm,
			label: shell:themeLabel(),
			tooltip: 'Toggle Light / Dark theme',
			onClick: shell:toggleTheme
		);
		local Node is aboutBtn: IconButton:make(
			svg: aboutSvg,
			label: 'About',
			tooltip: 'About Spectate System Monitor',
			onClick: shell:openAbout
		);
		return Bar(
			leftWidgets: Array([
				ImageSvg(svg: refreshSvg, widthPt: 11.0, heightPt: 11.0, useTint: true) as Node,
				SelectDropdown(
					optionsEmitter: shell:refreshRateOptions(),
					selectedIndex: shell:refreshRateIndex(),
					compact: true,
					tooltip: 'Monitor refresh rate',
					onSelect: shell:onRefreshRateChange
				) as Node
			]),
			rightWidgets: Array([
				themeBtn,
				aboutBtn
			]),
			drawTopBorder: true,
			drawBottomBorder: false
		);
	}
}
