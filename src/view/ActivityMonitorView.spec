#! Package specLangSpectate:view
#! Pure declarative Activity Monitor tab view backed by reactive `base:stitch:Chart`.

## Builds the Activity Monitor page: CPU (1/2), Memory (1/4), GPU Usage + GPU Memory (1/4).
Class is ActivityMonitorView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'chart', [ChartAnnotation, ChartColor, ChartColorRule, ChartLegend, ChartLegendItem, ChartThreshold, IChartLayer]],
		['base', 'chart', 'layer', 'graph', LineOverlapMode],
		['base', 'signal', [BoolEmitter, FloatEmitter, TextEmitter]],
		['base', 'stitch', [
			AnnotationLayer, ArcGaugeLayer, Bar, BarLayer, Chart, Clickable,
			GridLayer, GroupBox, Label, Line, StackedLineLayer
		]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Align, Center, Column, Node, Padding, Row, ZStack]],
		['specLangSpectate', 'adapter', ChartUiAdapter],
		['specLangSpectate', 'coordinator', 'interfaces', IActivityCoordinator],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', [IconButton, WindowControlChrome]]
	];

	local held Function of Node is buildTempSpeedGauge(
		BoolEmitter is visible,
		FloatEmitter is tempC,
		TextEmitter is tempLabel,
		TextEmitter is freqLabel,
		Function is onToggleUnit
	){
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
					value: tempC,
					colorRule: tempColorRule,
					showLabel: false,
					bottomLabel: freqLabel,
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
					tooltip: MonitorLabels:TIP_TEMP_UNIT,
					onClick: onToggleUnit,
					child: Label(text: tempLabel, sizeMultiplier: 0.88, bold: true) as Node
				) as Node
			) as Node
		);
		return ZStack(
			visible: visible,
			children: Array([tempGaugeChart as Node, tempUnitBtn])
		);
	}

	local held Function of Node is buildTempGauge(IActivityCoordinator is activity){
		return ActivityMonitorView:buildTempSpeedGauge(
			visible: activity:showCpuTemp,
			tempC: activity:cpuTempC,
			tempLabel: activity:cpuTempLabel,
			freqLabel: activity:cpuFreqLabel,
			onToggleUnit: activity:toggleTempUnit
		);
	}

	local held Function of Node is buildCpuDetailsRow(IActivityCoordinator is activity, ChartColorRule is coreColorRule){
		local Chart is barChart: (
			layers: Array([
				GridLayer(rows: 2, cols: 0, showBackground: true, showBorder: false, showYLabels: true, unitSuffix: MonitorLabels:UNIT_PCT) as IChartLayer,
				BarLayer(
					values: activity:cpuCoreBars,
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
			visible: activity:showCoreBars
		);
		return Row(
			gapPt: 6.0,
			crossAlign: Align:CENTER,
			flexFlags: Array([true, true, false, true]),
			children: Array([
				Padding(all: 0.0, visible: activity:centerTempGauge, child: Node()) as Node,
				barChart as Node,
				ActivityMonitorView:buildTempGauge(activity: activity),
				Padding(all: 0.0, visible: activity:centerTempGauge, child: Node()) as Node
			])
		);
	}

	local held Function of Node is buildCpuBox(
		IActivityCoordinator is activity,
		ChartUiAdapter is charts,
		ChartColorRule is coreColorRule
	){
		local Chart is lineChart: (
			layers: Array([
				GridLayer(rows: 4, cols: 6, showBackground: true, showBorder: true, showYLabels: true, unitSuffix: MonitorLabels:UNIT_PCT) as IChartLayer,
				StackedLineLayer(
					series: charts:map(source: activity:cpuSeries, fillAlpha: 77),
					colorRule: coreColorRule,
					fillAlpha: 77,
					overlapMode: LineOverlapMode:TINT_BLEND
				) as IChartLayer
			]),
			minY: 0.0,
			maxY: activity:maxStackedY,
			plotPadLeftPt: 40.0,
			plotPadRightPt: 8.0,
			plotPadTopPt: 6.0,
			plotPadBottomPt: 6.0,
			minHeightPt: 90.0
		);
		return GroupBox(
			title: activity:cpuTitle,
			paddingPt: 6.0,
			child: Column(
				gapPt: 4.0,
				flexFlags: Array([true, false]),
				children: Array([
					lineChart as Node,
					ActivityMonitorView:buildCpuDetailsRow(activity: activity, coreColorRule: coreColorRule)
				])
			) as Node
		);
	}

	local held Function of Node is buildMemBox(
		IActivityCoordinator is activity,
		ChartUiAdapter is charts,
		ChartColorRule is coreColorRule
	){
		local Chart is memChart: (
			layers: Array([
				GridLayer(rows: 2, cols: 6, showBackground: true, showBorder: true, showYLabels: true, unitSuffix: MonitorLabels:UNIT_GB) as IChartLayer,
				StackedLineLayer(
					series: charts:map(source: activity:memorySeries, fillAlpha: 77),
					useSeriesColor: true,
					fillAlpha: 77,
					unitSuffix: MonitorLabels:UNIT_GB,
					overlapMode: LineOverlapMode:BLEND
				) as IChartLayer
			]),
			minY: 0.0,
			maxY: activity:memoryMaxGb,
			plotPadLeftPt: 44.0,
			plotPadRightPt: 8.0,
			plotPadTopPt: 6.0,
			plotPadBottomPt: 6.0,
			minHeightPt: 56.0
		);
		local Chart is swapGaugeChart: (
			layers: Array([
				ArcGaugeLayer(
					value: activity:swapUsedPct,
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
						Label(text: activity:swapUsedLabel, sizeMultiplier: 0.72, bold: true) as Node,
						Line(orientation: 0, lengthPt: 38.0, thicknessPt: 1.0) as Node,
						Label(text: activity:swapTotalLabel, sizeMultiplier: 0.72, muted: true) as Node
					])
				) as Node
			) as Node
		);
		local Node is swapGauge: ZStack(
			visible: activity:showSwap,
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
		return GroupBox(title: activity:memoryTitle, titleTrailing: memLegend as Node, paddingPt: 6.0, child: memRow);
	}

	local held Function of Node is buildGpuRow(
		IActivityCoordinator is activity,
		ChartUiAdapter is charts,
		ChartColorRule is coreColorRule
	){
		local Chart is gpuUsageChart: (
			layers: Array([
				GridLayer(rows: 2, cols: 3, showBackground: true, showBorder: true, showYLabels: true, unitSuffix: MonitorLabels:UNIT_PCT) as IChartLayer,
				StackedLineLayer(
					series: charts:map(source: activity:gpuUsageSeries, fillAlpha: 77),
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
				GridLayer(rows: 2, cols: 3, showBackground: true, showBorder: true, showYLabels: true, unitSuffix: MonitorLabels:UNIT_GB) as IChartLayer,
				StackedLineLayer(
					series: charts:map(source: activity:gpuMemorySeries, fillAlpha: 77),
					colorRule: ChartColorRule(baseColor: ChartColor:MUTED),
					fillAlpha: 77,
					unitSuffix: MonitorLabels:UNIT_GB
				) as IChartLayer
			]),
			minY: 0.0,
			maxY: activity:gpuMemoryMaxGb,
			plotPadLeftPt: 44.0,
			plotPadRightPt: 6.0,
			plotPadTopPt: 6.0,
			plotPadBottomPt: 6.0,
			minHeightPt: 56.0
		);
		local Node is usageCol: Column(
			gapPt: 2.0,
			flexFlags: Array([true, false]),
			children: Array([
				gpuUsageChart as Node,
				Padding(
					left: 40.0,
					right: 6.0,
					child: Center(child: Label(text: activity:gpuUsageTitle, muted: true, sizeMultiplier: 0.85) as Node) as Node
				) as Node
			])
		);
		local Node is memCol: Column(
			gapPt: 2.0,
			flexFlags: Array([true, false]),
			children: Array([
				gpuMemChart as Node,
				Padding(
					left: 44.0,
					right: 6.0,
					child: Center(child: Label(text: activity:gpuMemoryTitle, muted: true, sizeMultiplier: 0.85) as Node) as Node
				) as Node
			])
		);
		local Node is gpuTempGauge: ActivityMonitorView:buildTempSpeedGauge(
			visible: activity:showCpuTemp,
			tempC: activity:gpuTempC,
			tempLabel: activity:gpuTempLabel,
			freqLabel: activity:gpuFreqLabel,
			onToggleUnit: activity:toggleTempUnit
		);
		local Node is gpuRow: Row(
			gapPt: 6.0,
			crossAlign: Align:CENTER,
			flexFlags: Array([true, true, false]),
			children: Array([usageCol, memCol, gpuTempGauge])
		);
		return GroupBox(title: activity:gpuTitle, paddingPt: 6.0, child: gpuRow);
	}

	## Returns the pure declarative Activity Monitor tab page bound to [activity] and [charts].
	##
	## @param activity: Activity Monitor coordination contract supplying chart series and toggles.
	## @param charts: Chart UI adapter mapping pure series data to `ChartSeries`.
	## @return: Declarative Activity Monitor [Node] tree.
	held Function of Node is build(IActivityCoordinator is activity, ChartUiAdapter is charts){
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
				ActivityMonitorView:buildMemBox(activity: activity, charts: charts, coreColorRule: coreColorRule),
				ActivityMonitorView:buildGpuRow(activity: activity, charts: charts, coreColorRule: coreColorRule)
			])
		);
		local Node is chartsArea: Padding(
			bottom: 6.0,
			child: Column(
				gapPt: 6.0,
				flexFlags: Array([true, true]),
				children: Array([
					ActivityMonitorView:buildCpuBox(activity: activity, charts: charts, coreColorRule: coreColorRule),
					bottomHalf
				])
			) as Node
		);
		local Node is winBtn: WindowControlChrome:build(
			label: activity:cpuWindowLabel,
			input: activity:cpuWindowInput,
			open: activity:cpuPopoverOpen,
			onToggle: activity:toggleWindowPopover,
			onChange: activity:onWindowInputChange,
			onSubmit: activity:applyWindowSeconds,
			onApply: activity:applyPendingWindowSeconds
		);
		local Node is footer: Bar(
			leftText: activity:cpuSummary,
			centerWidgets: Array([winBtn]),
			rightWidgets: Array([
				IconButton:makeIconOnly(svg: activity:coreBarsIcon(), tooltip: MonitorLabels:TIP_CORE_BARS, onClick: activity:toggleCoreBars),
				IconButton:makeIconOnly(svg: activity:flameIcon(), tooltip: MonitorLabels:TIP_CPU_TEMP, onClick: activity:toggleCpuTemp),
				IconButton:makeIconOnly(svg: activity:swapIcon(), tooltip: MonitorLabels:TIP_SWAP, onClick: activity:toggleSwap)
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
