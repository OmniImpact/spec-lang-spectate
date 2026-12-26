#! Package specLangSpectate:view
#! Pure declarative mini per-process monitor window view (Status / Manage tabs + Opacity / Pin).

## Builds the compact secondary window UI bound to [IMiniMonitorCoordinator].
Class is MiniMonitorView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'chart', [ChartSeries, IChartLayer]],
		['base', 'chart', 'layer', 'graph', LineOverlapMode],
		['base', 'scrap', [ScrollView, Tooltip]],
		['base', 'signal', [BoolEmitter, FloatEmitter, ListEmitter, TextEmitter]],
		['base', 'stitch', [Bar, Chart, Clickable, GridLayer, GroupBox, ImageSvg, Label, LineLayer, ListColumn, Panel, Slider, TabContainer]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Column, Node, Padding, Row, ZStack]],
		['specLangSpectate', 'coordinator', 'interfaces', [IActivityCoordinator, IMiniMonitorCoordinator, ISystemNetworkCoordinator]],
		['specLangSpectate', 'model', MiniProcessCardRow],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', IconButton]
	];

	local held Function of Node is miniChart(
		ListEmitter of ChartSeries is series,
		Float | FloatEmitter is maxY,
		String | TextEmitter is unitSuffix,
		Float is padLeft,
		String is tooltipUnitSuffix: '',
		Int is fillAlpha: 64,
		Boolean | BoolEmitter is visible: true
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
			minHeightPt: 48.0,
			visible: visible
		);
	}

	local held Function of Node is statusTab(
		IMiniMonitorCoordinator is mini,
		IActivityCoordinator is activity,
		ISystemNetworkCoordinator is sysNet
	){
		local Node is topRow: Row(
			gapPt: 6.0,
			flexFlags: Array([true, true, true]),
			children: Array([
				GroupBox(
					title: mini:cpuTitle,
					paddingPt: 4.0,
					child: MiniMonitorView:miniChart(series: mini:cpuSeries, maxY: 100.0, unitSuffix: '%', padLeft: 30.0, tooltipUnitSuffix: '%')
				),
				GroupBox(
					title: mini:memTitle,
					paddingPt: 4.0,
					child: MiniMonitorView:miniChart(series: mini:memSeries, maxY: mini:memMax, unitSuffix: mini:memUnit, padLeft: 44.0)
				),
				GroupBox(
					title: MonitorLabels:IO_RATE,
					paddingPt: 4.0,
					child: MiniMonitorView:miniChart(series: mini:ioSeries, maxY: mini:ioMaxMb, unitSuffix: '', padLeft: 24.0, fillAlpha: 32)
				)
			])
		);
		local Node is gpuBody: ZStack(children: Array([
			MiniMonitorView:miniChart(series: mini:gpuSeries, maxY: 100.0, unitSuffix: '%', padLeft: 28.0, tooltipUnitSuffix: '%', visible: mini:hasGpu),
			MiniMonitorView:miniChart(series: activity:gpuUsageSeries, maxY: 100.0, unitSuffix: '%', padLeft: 28.0, tooltipUnitSuffix: '%', visible: mini:noGpu)
		]));
		local Node is gpuMemBody: MiniMonitorView:miniChart(
			series: activity:gpuMemorySeries,
			maxY: activity:gpuMemoryMaxGb,
			unitSuffix: '',
			padLeft: 24.0
		);
		local Node is netBody: MiniMonitorView:miniChart(
			series: sysNet:networkSeries,
			maxY: sysNet:networkMaxMb,
			unitSuffix: '',
			padLeft: 24.0,
			fillAlpha: 0
		);
		local Node is botRow: Row(
			gapPt: 6.0,
			flexFlags: Array([true, true, true]),
			children: Array([
				GroupBox(title: mini:gpuTitle, paddingPt: 4.0, child: gpuBody),
				GroupBox(title: MonitorLabels:GPU_MEM_TOTAL, paddingPt: 4.0, child: gpuMemBody),
				GroupBox(title: MonitorLabels:NET_RATE_TOTAL, paddingPt: 4.0, child: netBody)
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

	local held Function of Node is buildProcessCard(MiniProcessCardRow is card, Function(Int) is onSelect){
		return Clickable(
			compact: true,
			expand: true,
			alignStart: true,
			selected: card:selected,
			padXPt: 8.0,
			padYPt: 5.0,
			onClick: local Function(){ onSelect(card:pid); },
			child: Column(
				gapPt: 2.0,
				children: Array([
					Label(text: card:title, bold: true, sizeMultiplier: 0.90) as Node,
					Label(text: card:line1, sizeMultiplier: 0.85) as Node,
					Label(text: card:line2, sizeMultiplier: 0.85) as Node,
					Label(text: card:line3, sizeMultiplier: 0.82, muted: true, wrap: true) as Node
				])
			) as Node
		);
	}

	local held Function of Node is manageTab(IMiniMonitorCoordinator is mini){
		local Function(Int) is selectFn: mini:selectCardPid;
		local ListColumn of MiniProcessCardRow is cardsCol: (
			items: mini:detailCards,
			gapPt: 6.0,
			itemBuilder: local Function of Node(MiniProcessCardRow is card){
				return MiniMonitorView:buildProcessCard(card: card, onSelect: selectFn);
			}
		);
		local Node is scroll: ScrollView(
			child: Padding(left: 6.0, right: 6.0, top: 6.0, bottom: 6.0, child: cardsCol as Node) as Node,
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

	## Returns the pure declarative mini-monitor window [Node] tree bound to [mini].
	held Function of Node is build(
		IMiniMonitorCoordinator is mini,
		IActivityCoordinator is activity,
		ISystemNetworkCoordinator is sysNet
	){
		local Node is opacityBtn: Clickable(
			compact: true,
			tooltip: 'Adjust window opacity',
			onClick: mini:toggleOpacityPopover,
			child: ImageSvg(svg: mini:opacityIcon(), widthPt: 13.0, heightPt: 13.0, useTint: true) as Node
		);
		local Node is pinBtn: Clickable(
			compact: true,
			tooltip: 'Pin borderless on top & lock',
			onClick: mini:togglePin,
			child: ImageSvg(svg: mini:pinIcon(), widthPt: 13.0, heightPt: 13.0, useTint: true) as Node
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
				tooltip: 'Window opacity (%)',
				onChange: mini:onOpacityChange
			) as Node
		);
		local TabContainer is tabs: (
			titlesEmitter: mini:tabTitles,
			pages: Array([MiniMonitorView:statusTab(mini: mini, activity: activity, sysNet: sysNet), MiniMonitorView:manageTab(mini: mini)]),
			selectedIndex: mini:selectedTab,
			onTabChange: mini:onTabChange
		);
		local Node is pinRow: Row(
			gapPt: 4.0,
			flexFlags: Array([true, false, false]),
			children: Array([
				Label(text: '') as Node,
				Padding(top: 3.0, child: opacityBtn) as Node,
				Padding(right: 6.0, top: 3.0, child: pinBtn) as Node
			])
		);
		local Node is popRow: Row(
			flexFlags: Array([true, false]),
			children: Array([
				Label(text: '') as Node,
				Padding(right: 6.0, top: 2.0, child: opacityPopover) as Node
			])
		);
		local Node is topRightPin: Column(
			flexFlags: Array([false, false, true]),
			children: Array([pinRow, popRow, Label(text: '') as Node])
		);
		local Node is rootStack: ZStack(children: Array([tabs as Node, topRightPin]));
		local Tooltip is tipOverlay: ();
		tipOverlay:setTarget(root: rootStack);
		return ZStack(children: Array([rootStack, tipOverlay as Node]));
	}
}
