#! Package specLangSpectate:view
#! Pure declarative bottom application status bar (refresh rate, theme toggle, About).

## Builds the shared application footer bar bound to [IShellCoordinator].
Class is StatusBarView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'stitch', [Bar, ImageSvg, SelectDropdown]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', Node],
		['specLangSpectate', 'coordinator', 'interfaces', IShellCoordinator],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', IconButton]
	];

	## Builds the pure declarative bottom [Bar] bound to [shell].
	##
	## @param shell: Shell coordination contract supplying refresh-rate, theme, and About emitters.
	## @return: Declarative application status [Bar] node.
	held Function of Node is build(IShellCoordinator is shell){
		local Node is themeBtn: IconButton:make(
			svg: shell:themeIcon,
			label: shell:themeLabel,
			tooltip: MonitorLabels:TIP_THEME,
			onClick: shell:toggleTheme
		);
		local Node is aboutBtn: IconButton:make(
			svg: shell:aboutIcon(),
			label: MonitorLabels:ABOUT,
			tooltip: MonitorLabels:TIP_ABOUT,
			onClick: shell:openAbout
		);
		return Bar(
			centerText: shell:shortcutHint,
			leftWidgets: Array([
				ImageSvg(svg: shell:refreshIcon(), widthPt: 11.0, heightPt: 11.0, useTint: true) as Node,
				SelectDropdown(
					optionsEmitter: shell:refreshRateOptions,
					selectedIndex: shell:refreshRateIndex,
					compact: true,
					tooltip: MonitorLabels:TIP_REFRESH_RATE,
					onSelect: shell:onRefreshRateChange
				) as Node
			]),
			rightWidgets: Array([themeBtn, aboutBtn]),
			drawTopBorder: true,
			drawBottomBorder: false
		);
	}
}
