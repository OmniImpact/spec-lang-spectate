#! Package specLangSpectate:view
#! Pure declarative bottom application status bar (refresh rate, theme toggle, About).

## Builds the shared application footer bar bound to [IShellCoordinator].
Class is StatusBarView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'stitch', [Bar, Clickable, ImageSvg, Label, SelectDropdown]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Align, Node, Row, ZStack]],
		['specLangSpectate', 'coordinator', 'interfaces', IShellCoordinator],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', IconButton]
	];

	## Builds the pure declarative bottom [Bar] bound to [shell].
	##
	## @param shell: Shell coordination contract supplying refresh-rate, theme, and About emitters.
	## @return: Declarative application status [Bar] node.
	held Function of Node is build(IShellCoordinator is shell){
		local Node is themeIcon: ZStack(
			children: Array([
				ImageSvg(svg: shell:sunIcon(), widthPt: 11.0, heightPt: 11.0, useTint: true, visible: shell:isLightTheme()) as Node,
				ImageSvg(svg: shell:moonIcon(), widthPt: 11.0, heightPt: 11.0, useTint: true, visible: shell:isDarkTheme()) as Node
			])
		);
		local Node is themeBtn: Clickable(
			compact: true,
			tooltip: 'Toggle Light / Dark theme',
			onClick: shell:toggleTheme,
			child: Row(
				gapPt: 4.0,
				crossAlign: Align:CENTER,
				children: Array([
					themeIcon,
					Label(text: shell:themeLabel()) as Node
				])
			) as Node
		);
		local Node is aboutBtn: IconButton:make(
			svg: shell:aboutIcon(),
			label: MonitorLabels:ABOUT,
			tooltip: 'About Spectate System Monitor',
			onClick: shell:openAbout
		);
		return Bar(
			centerText: shell:shortcutHint(),
			leftWidgets: Array([
				ImageSvg(svg: shell:refreshIcon(), widthPt: 11.0, heightPt: 11.0, useTint: true) as Node,
				SelectDropdown(
					optionsEmitter: shell:refreshRateOptions(),
					selectedIndex: shell:refreshRateIndex(),
					compact: true,
					tooltip: 'Monitor refresh rate',
					onSelect: shell:onRefreshRateChange
				) as Node
			]),
			rightWidgets: Array([themeBtn, aboutBtn]),
			drawTopBorder: true,
			drawBottomBorder: false
		);
	}
}
