#! Package specLangSpectate:view
#! Pure declarative System & Network tab view (host details, unstacked RX/TX line chart, interfaces).

## Builds the System & Network tab page bound to [ISystemNetworkCoordinator] and [ChartUiAdapter].
Class is SystemNetworkView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'chart', [ChartColor, ChartLegend, ChartLegendItem, IChartLayer]],
		['base', 'chart', 'layer', 'graph', LineOverlapMode],
		['base', 'signal', TextEmitter],
		['base', 'stitch', [Bar, Chart, GridLayer, GroupBox, Label, LineLayer, ListColumn, Panel, ScrollView]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Align, Column, Node, Padding, Row]],
		['specLangSpectate', 'adapter', ChartUiAdapter],
		['specLangSpectate', 'coordinator', 'interfaces', ISystemNetworkCoordinator],
		['specLangSpectate', 'model', NetInterfaceRow],
		['specLangSpectate', 'util', MonitorLabels]
	];

	local held Function of Node is infoPair(String is keyLabel, TextEmitter is valEmitter){
		return Row(
			gapPt: 6.0,
			crossAlign: Align:CENTER,
			children: Array([
				Label(text: keyLabel, bold: true, muted: true) as Node,
				Label(text: valEmitter) as Node
			])
		);
	}

	local held Function of Node is buildHostBox(ISystemNetworkCoordinator is sysNet){
		local Node is leftCol: Column(
			gapPt: 3.0,
			children: Array([
				SystemNetworkView:infoPair(keyLabel: MonitorLabels:KEY_HOST, valEmitter: sysNet:hostnameLabel),
				SystemNetworkView:infoPair(keyLabel: MonitorLabels:KEY_OS, valEmitter: sysNet:osLabel),
				SystemNetworkView:infoPair(keyLabel: MonitorLabels:KEY_KERNEL, valEmitter: sysNet:kernelLabel),
				SystemNetworkView:infoPair(keyLabel: MonitorLabels:KEY_ARCH, valEmitter: sysNet:archLabel)
			])
		);
		local Node is rightCol: Column(
			gapPt: 3.0,
			children: Array([
				SystemNetworkView:infoPair(keyLabel: MonitorLabels:KEY_CPU, valEmitter: sysNet:cpuLabel),
				SystemNetworkView:infoPair(keyLabel: MonitorLabels:KEY_GPU, valEmitter: sysNet:gpuLabel),
				SystemNetworkView:infoPair(keyLabel: MonitorLabels:KEY_UPTIME, valEmitter: sysNet:uptimeLabel),
				SystemNetworkView:infoPair(keyLabel: MonitorLabels:KEY_LOAD, valEmitter: sysNet:loadAvgLabel)
			])
		);
		return GroupBox(
			title: MonitorLabels:HOST_DETAILS,
			paddingPt: 8.0,
			child: Row(
				gapPt: 20.0,
				flexFlags: Array([false, true]),
				children: Array([leftCol, rightCol])
			) as Node
		);
	}

	local held Function of Node is buildNetworkChartBox(ISystemNetworkCoordinator is sysNet, ChartUiAdapter is charts){
		local Chart is netChart: (
			layers: Array([
				GridLayer(rows: 3, cols: 6, showBackground: true, showBorder: true, showYLabels: true, unitSuffix: MonitorLabels:UNIT_MB_S) as IChartLayer,
				LineLayer(
					series: charts:map(source: sysNet:networkSeries, fillAlpha: 0),
					useSeriesColor: true,
					fillAlpha: 0,
					unitSuffix: MonitorLabels:UNIT_MB_S,
					overlapMode: LineOverlapMode:BLEND
				) as IChartLayer
			]),
			minY: 0.0,
			maxY: sysNet:networkMaxMb,
			plotPadLeftPt: 54.0,
			plotPadRightPt: 8.0,
			plotPadTopPt: 6.0,
			plotPadBottomPt: 6.0,
			minHeightPt: 90.0
		);
		local ChartLegend is netLegend: (items: Array([
			ChartLegendItem(label: MonitorLabels:RX, color: ChartColor:PASSIVE),
			ChartLegendItem(label: MonitorLabels:TX, color: ChartColor:ALERT)
		]));
		return GroupBox(
			title: sysNet:networkTitle,
			titleTrailing: netLegend as Node,
			paddingPt: 6.0,
			child: netChart as Node
		);
	}

	local held Function of Node is buildIfaceCard(NetInterfaceRow is row){
		return Panel(
			paddingPt: 6.0,
			child: Column(
				gapPt: 2.0,
				children: Array([
					Row(
						gapPt: 8.0,
						crossAlign: Align:CENTER,
						children: Array([
							Label(text: row:name(), bold: true) as Node,
							Label(text: row:statusText(), muted: true) as Node,
							Label(text: row:ratesText()) as Node
						])
					) as Node,
					Label(text: row:totalsText(), muted: true) as Node
				])
			) as Node
		);
	}

	## Returns the pure declarative System & Network tab page bound to [sysNet] and [charts].
	##
	## @param sysNet: System & Network coordination contract supplying host vitals and network series.
	## @param charts: Chart UI adapter mapping pure series data to `ChartSeries`.
	## @return: Declarative System & Network [Node] tree.
	held Function of Node is build(ISystemNetworkCoordinator is sysNet, ChartUiAdapter is charts){
		local ListColumn of NetInterfaceRow is ifaceCol: (
			items: sysNet:interfaces,
			gapPt: 6.0,
			itemBuilder: SystemNetworkView:buildIfaceCard
		);
		local Node is ifaceScroll: ScrollView(
			child: Padding(all: 4.0, child: ifaceCol as Node),
			horizontal: false,
			compact: true
		);
		local Node is ifaceBox: GroupBox(
			title: MonitorLabels:NETWORK_INTERFACES,
			paddingPt: 6.0,
			child: ifaceScroll
		);
		local Node is body: Padding(
			bottom: 6.0,
			child: Column(
				gapPt: 6.0,
				flexFlags: Array([false, true, true]),
				children: Array([
					SystemNetworkView:buildHostBox(sysNet: sysNet),
					SystemNetworkView:buildNetworkChartBox(sysNet: sysNet, charts: charts),
					ifaceBox
				])
			) as Node
		);
		local Node is footer: Bar(
			leftText: sysNet:footerSummary,
			drawTopBorder: true,
			drawBottomBorder: false
		);
		return Column(
			flexFlags: Array([true, false]),
			children: Array([body, footer])
		);
	}
}
