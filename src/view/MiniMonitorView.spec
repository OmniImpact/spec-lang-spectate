#! Package specLangSpectate:view
#! Pure declarative mini per-process monitor window view (Status / Manage tabs + Opacity / Pin).

## Builds the compact secondary window UI bound to [IMiniMonitorCoordinator] and [ChartUiAdapter].
Class is MiniMonitorView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'chart', [ChartSeries, IChartLayer]],
		['base', 'chart', 'layer', 'graph', LineOverlapMode],
		['base', 'signal', [FloatEmitter, ListEmitter, TextEmitter]],
		['base', 'stitch', [Bar, Chart, GridLayer, GroupBox, Label, LineLayer, ListColumn, Panel, ScrollView, Slider, TabContainer, Clickable]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Column, Node, Padding, Row, ZStack]],
		['specLangSpectate', 'adapter', ChartUiAdapter],
		['specLangSpectate', 'coordinator', 'interfaces', IMiniMonitorCoordinator],
		['specLangSpectate', 'model', MiniProcessCardRow],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', [IconButton, ViewChrome]]
	];

	local held Function of Node is miniChart(
		ListEmitter of ChartSeries is series,
		Float | FloatEmitter is maxY,
		String | TextEmitter is unitSuffix,
		Float is padLeft,
		String is tooltipUnitSuffix: '',
		Int is fillAlpha: 64
	){
		return Chart(
			layers: Array([
				GridLayer(rows: 2, cols: 3, showBackground: true, showBorder: true, showYLabels: true, unitSuffix: unitSuffix) as IChartLayer,
				LineLayer(
					series: series,
					useSeriesColor: true,
					fillAlpha: fillAlpha,
					unitSuffix: tooltipUnitSuffix,
					overlapMode: LineOverlapMode:BLEND
				) as IChartLayer
			]),
			minY: 0.0,
			maxY: maxY,
			plotPadLeftPt: padLeft,
			plotPadRightPt: 6.0,
			plotPadTopPt: 4.0,
			plotPadBottomPt: 4.0,
			minWidthPt: 80.0,
			minHeightPt: 48.0
		);
	}

	local held Function of Node is statusTab(IMiniMonitorCoordinator is mini, ChartUiAdapter is charts){
		local Node is topRow: Row(
			gapPt: 6.0,
			flexFlags: Array([true, true, true]),
			children: Array([
				GroupBox(
					title: mini:cpuTitle,
					paddingPt: 4.0,
					child: MiniMonitorView:miniChart(
						series: charts:map(source: mini:cpuSeries, fillAlpha: 64),
						maxY: 100.0,
						unitSuffix: MonitorLabels:UNIT_PCT,
						padLeft: 30.0,
						tooltipUnitSuffix: MonitorLabels:UNIT_PCT
					)
				),
				GroupBox(
					title: mini:memTitle,
					paddingPt: 4.0,
					child: MiniMonitorView:miniChart(
						series: charts:map(source: mini:memSeries, fillAlpha: 64),
						maxY: mini:memMax,
						unitSuffix: mini:memUnit,
						padLeft: 44.0
					)
				),
				GroupBox(
					title: MonitorLabels:IO_RATE,
					paddingPt: 4.0,
					child: MiniMonitorView:miniChart(
						series: charts:map(source: mini:ioSeries, fillAlpha: 32),
						maxY: mini:ioMaxMb,
						unitSuffix: '',
						padLeft: 24.0,
						fillAlpha: 32
					)
				)
			])
		);
		local Node is botRow: Row(
			gapPt: 6.0,
			flexFlags: Array([true, true, true]),
			children: Array([
				GroupBox(
					title: mini:gpuTitle,
					paddingPt: 4.0,
					child: MiniMonitorView:miniChart(
						series: charts:map(source: mini:gpuSeries, fillAlpha: 64),
						maxY: 100.0,
						unitSuffix: MonitorLabels:UNIT_PCT,
						padLeft: 28.0,
						tooltipUnitSuffix: MonitorLabels:UNIT_PCT
					)
				),
				GroupBox(
					title: MonitorLabels:GPU_MEM_TOTAL,
					paddingPt: 4.0,
					child: MiniMonitorView:miniChart(
						series: charts:map(source: mini:gpuMemorySeries, fillAlpha: 64),
						maxY: mini:gpuMemoryMaxGb,
						unitSuffix: '',
						padLeft: 24.0
					)
				),
				GroupBox(
					title: MonitorLabels:NET_RATE_TOTAL,
					paddingPt: 4.0,
					child: MiniMonitorView:miniChart(
						series: charts:map(source: mini:netSeries, fillAlpha: 0),
						maxY: mini:netMaxMb,
						unitSuffix: '',
						padLeft: 24.0,
						fillAlpha: 0
					)
				)
			])
		);
		return Padding(
			left: 6.0, right: 6.0, top: 4.0, bottom: 6.0,
			child: Column(
				gapPt: 6.0,
				flexFlags: Array([true, true]),
				children: Array([topRow, botRow])
			) as Node
		);
	}

	local held Function of Node is buildProcessCard(MiniProcessCardRow is card){
		return Clickable(
			compact: true,
			expand: true,
			alignStart: true,
			selected: card:selected(),
			padXPt: 8.0,
			padYPt: 5.0,
			onClick: card:onSelect(),
			child: Column(
				gapPt: 2.0,
				children: Array([
					Label(text: card:title(), bold: true, sizeMultiplier: 0.90) as Node,
					Label(text: card:line1(), sizeMultiplier: 0.85) as Node,
					Label(text: card:line2(), sizeMultiplier: 0.85) as Node,
					Label(text: card:line3(), sizeMultiplier: 0.82, muted: true, wrap: true) as Node
				])
			) as Node
		);
	}

	local held Function of Node is manageTab(IMiniMonitorCoordinator is mini){
		local ListColumn of MiniProcessCardRow is cardsCol: (
			items: mini:detailCards,
			gapPt: 6.0,
			itemBuilder: MiniMonitorView:buildProcessCard
		);
		local Node is scroll: ScrollView(
			child: Padding(all: 6.0, child: cardsCol as Node) as Node,
			horizontal: false,
			compact: true
		);
		local Node is framedScroll: Panel(paddingPt: 0.0, child: scroll);
		local Node is actions: Bar(
			centerWidgets: Array([
				IconButton:makeIconOnly(svg: mini:pauseIcon(), tooltip: MonitorLabels:PAUSE, visible: mini:canPause(), onClick: mini:pauseProcess),
				IconButton:makeIconOnly(svg: mini:resumeIcon(), tooltip: MonitorLabels:RESUME, visible: mini:canResume(), onClick: mini:resumeProcess),
				IconButton:makeIconOnly(svg: mini:interruptIcon(), tooltip: MonitorLabels:INTERRUPT, visible: mini:canInterrupt(), onClick: mini:interruptProcess),
				IconButton:makeIconOnly(svg: mini:reloadIcon(), tooltip: MonitorLabels:RELOAD, visible: mini:canReload(), onClick: mini:reloadProcess),
				IconButton:makeIconOnly(svg: mini:terminateIcon(), tooltip: MonitorLabels:TERMINATE, visible: mini:canTerminate(), onClick: mini:terminateProcess),
				IconButton:makeIconOnly(svg: mini:killIcon(), tooltip: MonitorLabels:KILL, visible: mini:canKill(), onClick: mini:killProcess)
			]),
			drawTopBorder: true,
			drawBottomBorder: false
		);
		return Column(
			flexFlags: Array([true, false]),
			children: Array([framedScroll, actions])
		);
	}

	## Returns the pure declarative mini-monitor window [Node] tree bound to [mini] and [charts].
	##
	## @param mini: Mini-monitor coordination contract.
	## @param charts: Chart UI adapter owned by the secondary window lifecycle.
	## @return: Root [Node] wrapped with a global tooltip overlay.
	held Function of Node is build(IMiniMonitorCoordinator is mini, ChartUiAdapter is charts){
		local Node is opacityBtn: IconButton:makeIconOnly(
			svg: mini:opacityIcon(),
			tooltip: MonitorLabels:TIP_OPACITY,
			onClick: mini:toggleOpacityPopover
		);
		local Node is pinBtn: IconButton:makeIconOnly(
			svg: mini:pinIcon(),
			tooltip: MonitorLabels:TIP_PIN,
			onClick: mini:togglePin
		);
		local Node is opacityPopover: Panel(
			visible: mini:opacityOpen,
			paddingPt: 6.0,
			child: Slider(
				minVal: 20.0,
				maxVal: 100.0,
				value: mini:opacityPct,
				step: 1.0,
				widthPt: 110.0,
				tooltip: MonitorLabels:TIP_OPACITY_SLIDER,
				onChange: mini:onOpacityChange
			) as Node
		);
		local TabContainer is tabs: (
			titlesEmitter: mini:tabTitles,
			pages: Array([MiniMonitorView:statusTab(mini: mini, charts: charts), MiniMonitorView:manageTab(mini: mini)]),
			selectedIndex: mini:selectedTab,
			onTabChange: mini:onTabChange
		);
		local Node is pinRow: Row(
			gapPt: 4.0,
			flexFlags: Array([true, false, false]),
			children: Array([
				Node(),
				Padding(top: 3.0, child: opacityBtn) as Node,
				Padding(right: 6.0, top: 3.0, child: pinBtn) as Node
			])
		);
		local Node is popRow: Row(
			flexFlags: Array([true, false]),
			children: Array([
				Node(),
				Padding(right: 6.0, top: 2.0, child: opacityPopover) as Node
			])
		);
		local Node is topRightPin: Column(
			flexFlags: Array([false, false, true]),
			children: Array([pinRow, popRow, Node()])
		);
		return ViewChrome:withTooltips(root: ZStack(children: Array([tabs as Node, topRightPin])));
	}
}
