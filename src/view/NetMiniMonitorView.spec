#! Package specLangSpectate:view
#! Pure declarative network interface mini-monitor window view.

## Builds the compact secondary window UI bound to [INetMiniMonitorCoordinator] and [ChartUiAdapter].
Class is NetMiniMonitorView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'stitch', [GroupBox, Label]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Align, Column, Node, Padding, Row, ZStack]],
		['specLangSpectate', 'adapter', ChartUiAdapter],
		['specLangSpectate', 'coordinator', 'interfaces', INetMiniMonitorCoordinator],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', [MiniMonitorChrome, NetworkChartBox, ViewChrome]]
	];

	local held Function of Node is buildDetailsBox(INetMiniMonitorCoordinator is mini){
		local Node is leftCol: Column(
			gapPt: 2.0,
			children: Array([
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_STATUS, valEmitter: mini:statusLabel, sizeMultiplier: 0.85),
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_SPEED, valEmitter: mini:speedLabel, sizeMultiplier: 0.85),
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_MAC, valEmitter: mini:macLabel, sizeMultiplier: 0.85),
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_IPV4, valEmitter: mini:ipv4Label, sizeMultiplier: 0.85)
			])
		);
		local Node is rightCol: Column(
			gapPt: 2.0,
			children: Array([
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_IPV6, valEmitter: mini:ipv6Label, sizeMultiplier: 0.85),
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_TOTALS, valEmitter: mini:totalsLabel, sizeMultiplier: 0.85),
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_PACKETS, valEmitter: mini:packetsLabel, sizeMultiplier: 0.85),
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_ERR_DROP, valEmitter: mini:errorsDropsLabel, sizeMultiplier: 0.85)
			])
		);
		return GroupBox(
			title: MonitorLabels:INTERFACE_DETAILS,
			paddingPt: 6.0,
			child: Row(
				gapPt: 16.0,
				flexFlags: Array([false, true]),
				children: Array([leftCol, rightCol])
			) as Node
		);
	}

	## Returns the pure declarative network interface mini-monitor [Node] tree.
	##
	## @param mini: Network interface mini-monitor coordination contract.
	## @param charts: Chart UI adapter owned by the secondary window lifecycle.
	## @return: Root [Node] wrapped with a global tooltip overlay.
	held Function of Node is build(INetMiniMonitorCoordinator is mini, ChartUiAdapter is charts){
		local Node is headerRow: Row(
			gapPt: 4.0,
			crossAlign: Align:CENTER,
			flexFlags: Array([true, false, false]),
			children: Array([
				Label(text: mini:windowTitle(), bold: true) as Node,
				MiniMonitorChrome:opacityButton(svg: mini:opacityIcon(), onClick: mini:toggleOpacityPopover),
				MiniMonitorChrome:pinButton(svg: mini:pinIcon(), onClick: mini:togglePin)
			])
		);
		local Node is content: Padding(
			all: 6.0,
			child: Column(
				gapPt: 6.0,
				flexFlags: Array([false, true, false]),
				children: Array([
					headerRow,
					NetworkChartBox:build(
						title: mini:ratesTitle,
						series: mini:trafficSeries,
						maxMb: mini:trafficMaxMb,
						charts: charts,
						gridRows: 2,
						gridCols: 4,
						plotPadLeftPt: 52.0,
						plotPadRightPt: 6.0,
						plotPadTopPt: 4.0,
						plotPadBottomPt: 4.0,
						minHeightPt: 76.0
					),
					NetMiniMonitorView:buildDetailsBox(mini: mini)
				])
			) as Node
		);
		local Node is popOverlay: MiniMonitorChrome:opacityOverlay(
			open: mini:opacityOpen,
			value: mini:opacityPct,
			onChange: mini:onOpacityChange,
			topOffsetPt: 24.0
		);
		return ViewChrome:withTooltips(root: ZStack(children: Array([content, popOverlay])));
	}
}
