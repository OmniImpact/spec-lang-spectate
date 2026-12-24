#! Package specLangSpectate:view
#! Pure declarative Activity Monitor tab view backed by reactive `base:stitch:Chart`.

## Builds the Activity Monitor page: CPU (1/2), Memory (1/4), GPU Usage + GPU Memory (1/4).
Class is ActivityMonitorView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'chart', [ChartAnnotation, ChartColor, ChartColorRule, ChartLegend, ChartLegendItem, ChartThreshold, IChartLayer]],
		['base', 'chart', 'layer', 'graph', LineOverlapMode],
		['base', 'scrap', Button],
		['base', 'stitch', [
			AnnotationLayer, ArcGaugeLayer, Bar, BarLayer, Chart, Clickable,
			GridLayer, GroupBox, ImageSvg, Label, Line, Panel, StackedLineLayer, TextInput
		]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Align, Center, Column, Node, Padding, Row, ZStack]],
		['specLangSpectate', 'coordinator', 'interfaces', IActivityCoordinator],
		['specLangSpectate', 'util', MonitorLabels]
	];

	local held Function of Node is buildCoreBarButton(IActivityCoordinator is activity){
		return Clickable(
			compact: true,
			tooltip: 'Toggle per-core bar chart',
			onClick: activity:toggleCoreBars,
			child: ImageSvg(
				svg: activity:coreBarsIcon(),
				widthPt: 13.0,
				heightPt: 13.0,
				useTint: true
			) as Node
		);
	}

	local held Function of Node is buildTempButton(IActivityCoordinator is activity){
		return Clickable(
			compact: true,
			tooltip: 'Toggle CPU temperature gauge',
			onClick: activity:toggleCpuTemp,
			child: ImageSvg(
				svg: activity:flameIcon(),
				widthPt: 13.0,
				heightPt: 13.0,
				useTint: true
			) as Node
		);
	}

	local held Function of Node is buildSwapButton(IActivityCoordinator is activity){
		return Clickable(
			compact: true,
			tooltip: 'Toggle Swap usage gauge',
			onClick: activity:toggleSwap,
			child: ImageSvg(
				svg: activity:swapIcon(),
				widthPt: 13.0,
				heightPt: 13.0,
				useTint: true
			) as Node
		);
	}

	local held Function of Node is buildWindowPopover(IActivityCoordinator is activity){
		local Node is popInput: TextInput(
			text: activity:cpuWindowInput(),
			placeholder: '30',
			minWidthPt: 48.0,
			maxWidthPt: 60.0,
			heightPt: 18.0,
			tooltip: 'Seconds to track (5–3600)',
			onChange: activity:onWindowInputChange,
			onSubmit: activity:applyWindowSeconds
		);
		local Node is popApply: Button(
			label: MonitorLabels:SET,
			onClick: activity:applyPendingWindowSeconds
		);
		local Node is popoverCard: Panel(
			paddingPt: 5.0,
			child: Row(
				gapPt: 4.0,
				crossAlign: Align:CENTER,
				children: Array([
					popInput,
					Label(text: 's') as Node,
					popApply
				])
			) as Node
		);
		local Node is popRow: Row(
			visible: activity:cpuPopoverOpen(),
			children: Array([Node(), popoverCard, Node()]),
			flexFlags: Array([true, false, true])
		);
		return Column(
			flexFlags: Array([true, false]),
			children: Array([
				Node(),
				Padding(bottom: 4.0, child: popRow)
			])
		);
	}

	local held Function of Node is buildCpuBox(IActivityCoordinator is activity, ChartColorRule is coreColorRule){
		local Chart is lineChart: (
			layers: Array([
				GridLayer(rows: 4, cols: 6, showBackground: true, showBorder: true, showYLabels: true, unitSuffix: '%') as IChartLayer,
				StackedLineLayer(
					series: activity:cpuSeries(),
					colorRule: coreColorRule,
					fillAlpha: 77,
					overlapMode: LineOverlapMode:TINT_BLEND
				) as IChartLayer
			]),
			minY: 0.0,
			maxY: activity:maxStackedY(),
			plotPadLeftPt: 40.0,
			plotPadRightPt: 8.0,
			plotPadTopPt: 6.0,
			plotPadBottomPt: 6.0,
			minHeightPt: 90.0
		);
		local Chart is barChart: (
			layers: Array([
				GridLayer(rows: 2, cols: 0, showBackground: true, showBorder: false, showYLabels: true, unitSuffix: '%') as IChartLayer,
				BarLayer(
					values: activity:cpuCoreBars(),
					colorRule: coreColorRule,
					fillAlpha: 205,
					gapPx: 3.0,
					showBackground: false,
					showBorder: true,
					showBarLabels: true
				) as IChartLayer,
				AnnotationLayer(annotations: Array([
					ChartAnnotation(value: 80.0, label: MonitorLabels:HIGH, color: ChartColor:NEGATIVE)
				])) as IChartLayer
			]),
			minY: 0.0,
			maxY: 100.0,
			plotPadLeftPt: 40.0,
			plotPadRightPt: 8.0,
			plotPadTopPt: 4.0,
			plotPadBottomPt: 16.0,
			minHeightPt: 60.0,
			heightPt: 78.0,
			showOverlay: true,
			visible: activity:showCoreBars()
		);
		local ChartColorRule is tempColorRule: (
			baseColor: ChartColor:MUTED,
			thresholds: Array([
				ChartThreshold(value: 90.0, color: ChartColor:ALERT, blend: 0.75),
				ChartThreshold(value: 100.0, color: ChartColor:NEGATIVE, blend: 0.85)
			])
		);
		local Chart is tempGaugeChart: (
			layers: Array([
				ArcGaugeLayer(
					value: activity:cpuTempC(),
					colorRule: tempColorRule,
					showLabel: false,
					bottomLabel: activity:cpuFreqLabel(),
					strokeWidthPt: 8.0,
					cornerRadiusPt: 2.0
				) as IChartLayer
			]),
			minY: 20.0,
			maxY: 120.0,
			plotPadLeftPt: 4.0,
			plotPadRightPt: 4.0,
			plotPadTopPt: 4.0,
			plotPadBottomPt: 16.0,
			minWidthPt: 92.0,
			minHeightPt: 78.0,
			widthPt: 92.0,
			heightPt: 78.0,
			showOverlay: false
		);
		local Node is tempUnitBtn: Center(
			child: Padding(
				top: 6.5,
				child: Clickable(
					compact: true,
					circular: true,
					diameterPt: 40.0,
					padXPt: 0.0,
					padYPt: 0.0,
					tooltip: 'Click to toggle °C / °F',
					onClick: activity:toggleTempUnit,
					child: Label(text: activity:cpuTempLabel(), sizeMultiplier: 0.88, bold: true) as Node
				) as Node
			) as Node
		);
		local Node is tempGauge: ZStack(
			visible: activity:showCpuTemp(),
			children: Array([tempGaugeChart as Node, tempUnitBtn])
		);
		local Node is detailsRow: Row(
			gapPt: 6.0,
			crossAlign: Align:CENTER,
			flexFlags: Array([true, true, false, true]),
			children: Array([
				Label(text: '', visible: activity:centerTempGauge()) as Node,
				barChart as Node,
				tempGauge,
				Label(text: '', visible: activity:centerTempGauge()) as Node
			])
		);
		return GroupBox(
			title: activity:cpuTitle(),
			paddingPt: 6.0,
			child: Column(
				gapPt: 4.0,
				flexFlags: Array([true, false]),
				children: Array([lineChart as Node, detailsRow])
			) as Node
		);
	}

	local held Function of Node is buildMemBox(IActivityCoordinator is activity, ChartColorRule is coreColorRule){
		local Chart is memChart: (
			layers: Array([
				GridLayer(rows: 2, cols: 6, showBackground: true, showBorder: true, showYLabels: true, unitSuffix: ' GB') as IChartLayer,
				StackedLineLayer(
					series: activity:memorySeries(),
					useSeriesColor: true,
					fillAlpha: 77,
					unitSuffix: ' GB',
					overlapMode: LineOverlapMode:BLEND
				) as IChartLayer
			]),
			minY: 0.0,
			maxY: activity:memoryMaxGb(),
			plotPadLeftPt: 44.0,
			plotPadRightPt: 8.0,
			plotPadTopPt: 6.0,
			plotPadBottomPt: 6.0,
			minHeightPt: 56.0
		);
		local Chart is swapGaugeChart: (
			layers: Array([
				ArcGaugeLayer(
					value: activity:swapUsedPct(),
					colorRule: coreColorRule,
					showLabel: false,
					bottomLabel: MonitorLabels:SWAP,
					strokeWidthPt: 8.0,
					cornerRadiusPt: 2.0
				) as IChartLayer
			]),
			minY: 0.0,
			maxY: 100.0,
			plotPadLeftPt: 4.0,
			plotPadRightPt: 4.0,
			plotPadTopPt: 4.0,
			plotPadBottomPt: 16.0,
			minWidthPt: 92.0,
			minHeightPt: 78.0,
			widthPt: 92.0,
			heightPt: 78.0,
			showOverlay: false
		);
		local Node is swapFraction: Center(
			child: Padding(
				top: 6.0,
				child: Column(
					gapPt: 1.5,
					crossAlign: Align:CENTER,
					children: Array([
						Label(text: activity:swapUsedLabel(), sizeMultiplier: 0.72, bold: true) as Node,
						Line(orientation: 0, lengthPt: 38.0, thicknessPt: 1.0) as Node,
						Label(text: activity:swapTotalLabel(), sizeMultiplier: 0.72, muted: true) as Node
					])
				) as Node
			) as Node
		);
		local Node is swapGauge: ZStack(
			visible: activity:showSwap(),
			children: Array([swapGaugeChart as Node, swapFraction])
		);
		local Node is memRow: Row(
			gapPt: 6.0,
			crossAlign: Align:CENTER,
			flexFlags: Array([true, false]),
			children: Array([memChart as Node, swapGauge])
		);
		local ChartLegend is memLegend: (items: Array([
			ChartLegendItem(label: MonitorLabels:USED, color: ChartColor:PASSIVE),
			ChartLegendItem(label: MonitorLabels:BUFFERS, color: ChartColor:ALERT),
			ChartLegendItem(label: MonitorLabels:CACHED, color: ChartColor:POSITIVE)
		]));
		return GroupBox(title: activity:memoryTitle(), titleTrailing: memLegend as Node, paddingPt: 6.0, child: memRow);
	}

	local held Function of Node is buildGpuRow(IActivityCoordinator is activity, ChartColorRule is coreColorRule){
		local Chart is gpuUsageChart: (
			layers: Array([
				GridLayer(rows: 2, cols: 3, showBackground: true, showBorder: true, showYLabels: true, unitSuffix: '%') as IChartLayer,
				StackedLineLayer(
					series: activity:gpuUsageSeries(),
					colorRule: coreColorRule,
					fillAlpha: 77
				) as IChartLayer
			]),
			minY: 0.0,
			maxY: 100.0,
			plotPadLeftPt: 40.0,
			plotPadRightPt: 6.0,
			plotPadTopPt: 6.0,
			plotPadBottomPt: 6.0,
			minHeightPt: 56.0
		);
		local Chart is gpuMemChart: (
			layers: Array([
				GridLayer(rows: 2, cols: 3, showBackground: true, showBorder: true, showYLabels: true, unitSuffix: ' GB') as IChartLayer,
				StackedLineLayer(
					series: activity:gpuMemorySeries(),
					colorRule: ChartColorRule(baseColor: ChartColor:MUTED),
					fillAlpha: 77,
					unitSuffix: ' GB'
				) as IChartLayer
			]),
			minY: 0.0,
			maxY: activity:gpuMemoryMaxGb(),
			plotPadLeftPt: 44.0,
			plotPadRightPt: 6.0,
			plotPadTopPt: 6.0,
			plotPadBottomPt: 6.0,
			minHeightPt: 56.0
		);
		return Row(
			gapPt: 6.0,
			flexFlags: Array([true, true]),
			children: Array([
				GroupBox(title: activity:gpuUsageTitle(), paddingPt: 6.0, child: gpuUsageChart as Node),
				GroupBox(title: activity:gpuMemoryTitle(), paddingPt: 6.0, child: gpuMemChart as Node)
			])
		);
	}

	## Returns the pure declarative Activity Monitor tab page bound to [activity].
	##
	## @param activity: Activity Monitor coordination contract supplying chart series and toggles.
	## @return: Declarative Activity Monitor [Node] tree.
	held Function of Node is build(IActivityCoordinator is activity){
		local ChartColorRule is coreColorRule: (
			baseColor: ChartColor:MUTED,
			thresholds: Array([
				ChartThreshold(value: 70.0, color: ChartColor:ALERT, blend: 0.65),
				ChartThreshold(value: 90.0, color: ChartColor:NEGATIVE, blend: 0.75)
			])
		);
		local Node is bottomHalf: Column(
			gapPt: 6.0,
			flexFlags: Array([true, true]),
			children: Array([
				ActivityMonitorView:buildMemBox(activity: activity, coreColorRule: coreColorRule),
				ActivityMonitorView:buildGpuRow(activity: activity, coreColorRule: coreColorRule)
			])
		);
		local Node is chartsArea: ZStack(
			children: Array([
				Padding(
					bottom: 6.0,
					child: Column(
						gapPt: 6.0,
						flexFlags: Array([true, true]),
						children: Array([
							ActivityMonitorView:buildCpuBox(activity: activity, coreColorRule: coreColorRule),
							bottomHalf
						])
					) as Node
				) as Node,
				ActivityMonitorView:buildWindowPopover(activity: activity)
			])
		);
		local Node is winBtn: Clickable(
			compact: true,
			tooltip: 'Set chart history window (seconds)',
			onClick: activity:toggleWindowPopover,
			child: Label(text: activity:cpuWindowLabel()) as Node
		);
		local Node is footer: Bar(
			leftText: activity:cpuSummary(),
			centerWidgets: Array([winBtn]),
			rightWidgets: Array([
				ActivityMonitorView:buildCoreBarButton(activity: activity),
				ActivityMonitorView:buildTempButton(activity: activity),
				ActivityMonitorView:buildSwapButton(activity: activity)
			]),
			drawTopBorder: true,
			drawBottomBorder: false
		);
		return Column(
			flexFlags: Array([true, false]),
			children: Array([chartsArea, footer])
		);
	}
}
