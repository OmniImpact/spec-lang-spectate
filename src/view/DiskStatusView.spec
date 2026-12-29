#! Package specLangSpectate:view
#! Pure declarative Disk Status tab view grouping mounted partitions under physical disks,
#! with per-partition fullness gauges, Read/Write line charts, and an unmounted partitions list.

## Builds the scrollable Disk Status tab page bound to [IDiskCoordinator] and [ChartUiAdapter].
Class is DiskStatusView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'chart', [ChartColor, ChartColorRule, ChartLegend, ChartLegendItem, ChartThreshold, IChartLayer]],
		['base', 'chart', 'layer', 'graph', LineOverlapMode],
		['base', 'fabric', StrokeStyle],
		['base', 'stitch', [ArcGaugeLayer, Bar, Chart, GridLayer, GroupBox, Label, Line, LineLayer, ListColumn, Panel, ScrollView]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Align, Center, Column, Node, Padding, Row, ZStack]],
		['specLangSpectate', 'adapter', ChartUiAdapter],
		['specLangSpectate', 'coordinator', 'interfaces', [IChartWindowCoordinator, IDiskCoordinator]],
		['specLangSpectate', 'model', [DiskGroupRow, DiskVolumeRow, UnmountedPartitionRow]],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', WindowControlChrome]
	];

	local held Function of Node is buildUsageGauge(DiskVolumeRow is vol){
		local ChartColorRule is gaugeRule: (
			baseColor: ChartColor:MUTED,
			thresholds: Array([
				ChartThreshold(value: 75.0, color: ChartColor:ALERT, blend: 0.65),
				ChartThreshold(value: 90.0, color: ChartColor:NEGATIVE, blend: 0.75)
			])
		);
		local Chart is gaugeChart: (
			layers: Array([
				ArcGaugeLayer(
					value: vol:usedPct,
					colorRule: gaugeRule,
					showLabel: false,
					bottomLabel: vol:mount(),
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
			minWidthPt: 96.0,
			minHeightPt: 82.0,
			widthPt: 96.0,
			heightPt: 82.0,
			showOverlay: false
		);
		local Node is fraction: Center(
			child: Padding(
				top: 6.0,
				child: Column(
					gapPt: 1.5,
					crossAlign: Align:CENTER,
					children: Array([
						Label(text: vol:usedShortLabel, sizeMultiplier: 0.70, bold: true) as Node,
						Line(orientation: 0, lengthPt: 40.0, thicknessPt: 1.0) as Node,
						Label(text: vol:totalShortLabel, sizeMultiplier: 0.70, muted: true) as Node
					])
				) as Node
			) as Node
		);
		return ZStack(children: Array([gaugeChart as Node, fraction]));
	}

	local held Function of Node is buildPartitionCard(DiskVolumeRow is vol, ChartUiAdapter is charts){
		local Chart is ioChart: (
			layers: Array([
				GridLayer(rows: 2, cols: 4, showBackground: true, showBorder: true, showYLabels: true, unitSuffix: MonitorLabels:UNIT_MB_S) as IChartLayer,
				LineLayer(
					series: charts:map(source: vol:ioSeries, fillAlpha: 0),
					useSeriesColor: true,
					fillAlpha: 0,
					unitSuffix: MonitorLabels:UNIT_MB_S,
					overlapMode: LineOverlapMode:BLEND
				) as IChartLayer
			]),
			minY: 0.0,
			maxY: vol:ioMaxMb,
			plotPadLeftPt: 52.0,
			plotPadRightPt: 6.0,
			plotPadTopPt: 4.0,
			plotPadBottomPt: 4.0,
			minHeightPt: 54.0,
			heightPt: 62.0
		);
		local ChartLegend is ioLegend: (items: Array([
			ChartLegendItem(label: MonitorLabels:READ, color: ChartColor:POSITIVE),
			ChartLegendItem(label: MonitorLabels:WRITE, color: ChartColor:ALERT)
		]));
		local Node is headerRow: Row(
			gapPt: 8.0,
			crossAlign: Align:CENTER,
			flexFlags: Array([true, false]),
			children: Array([
				Label(text: vol:subtitle, bold: true) as Node,
				ioLegend as Node
			])
		);
		local Node is rightCol: Column(
			gapPt: 3.0,
			flexFlags: Array([false, false, false, false]),
			children: Array([
				headerRow,
				Label(text: vol:usageText, muted: true, sizeMultiplier: 0.85) as Node,
				Column(
					gapPt: 2.0,
					visible: vol:hasIo,
					children: Array([
						ioChart as Node,
						Row(
							gapPt: 8.0,
							crossAlign: Align:CENTER,
							flexFlags: Array([true, false]),
							children: Array([
								Label(text: vol:ioRatesText, sizeMultiplier: 0.85) as Node,
								Label(text: vol:ioTotalsText, muted: true, sizeMultiplier: 0.82) as Node
							])
						) as Node
					])
				) as Node
			])
		);
		return Panel(
			paddingPt: 6.0,
			child: Row(
				gapPt: 10.0,
				crossAlign: Align:CENTER,
				flexFlags: Array([false, true]),
				children: Array([
					DiskStatusView:buildUsageGauge(vol: vol),
					rightCol
				])
			) as Node
		);
	}

	local held Function of Node is buildDiskGroup(DiskGroupRow is group, ChartUiAdapter is charts){
		local ListColumn of DiskVolumeRow is partsCol: (
			items: group:partitions,
			gapPt: 6.0,
			itemBuilder: local Function of Node(DiskVolumeRow is vol){
				return DiskStatusView:buildPartitionCard(vol: vol, charts: charts);
			}
		);
		return GroupBox(
			title: group:title,
			paddingPt: 6.0,
			child: partsCol as Node
		);
	}

	local held Function of Node is buildUnmountedRow(UnmountedPartitionRow is row){
		local Node is leader: Line(
			orientation: 0,
			thicknessPt: 1.0,
			style: StrokeStyle:DOTTED
		);
		return Padding(
			left: 4.0, right: 4.0, top: 2.0, bottom: 2.0,
			child: Row(
				gapPt: 6.0,
				crossAlign: Align:CENTER,
				flexFlags: Array([false, false, true, false]),
				children: Array([
					Label(text: row:device(), bold: true) as Node,
					Label(text: row:infoText, muted: true, sizeMultiplier: 0.88) as Node,
					leader,
					Label(text: row:ioRatesText, muted: true, sizeMultiplier: 0.85) as Node
				])
			) as Node
		);
	}

	## Returns the pure declarative Disk Status tab page bound to [disk] and [charts].
	##
	## @param disk: Disk Status coordination contract supplying disk groups, unmounted list, and summary.
	## @param charts: Chart UI adapter mapping pure series data to `ChartSeries`.
	## @return: Declarative Disk Status [Node] tree.
	held Function of Node is build(IDiskCoordinator is disk, ChartUiAdapter is charts){
		local ListColumn of DiskGroupRow is groupCol: (
			items: disk:diskGroups,
			gapPt: 8.0,
			itemBuilder: local Function of Node(DiskGroupRow is group){
				return DiskStatusView:buildDiskGroup(group: group, charts: charts);
			}
		);
		local ListColumn of UnmountedPartitionRow is unmountedCol: (
			items: disk:unmountedPartitions,
			gapPt: 2.0,
			itemBuilder: DiskStatusView:buildUnmountedRow
		);
		local Node is unmountedBox: GroupBox(
			title: MonitorLabels:UNMOUNTED_PARTITIONS,
			paddingPt: 6.0,
			visible: disk:hasUnmountedPartitions,
			child: unmountedCol as Node
		);
		local Node is content: Padding(
			all: 4.0,
			child: Column(
				gapPt: 8.0,
				children: Array([groupCol as Node, unmountedBox])
			)
		);
		local Node is scroll: ScrollView(child: content, horizontal: false, compact: true);
		local Node is framed: Panel(paddingPt: 2.0, child: scroll);
		local IChartWindowCoordinator is win: disk:windowControl();
		local Node is winBtn: WindowControlChrome:build(
			label: win:windowLabel,
			input: win:windowInput,
			open: win:windowPopoverOpen,
			onToggle: win:toggleWindowPopover,
			onChange: win:onWindowInputChange,
			onSubmit: win:applyWindowSeconds,
			onApply: win:applyPendingWindowSeconds
		);
		local Node is footer: Bar(
			leftText: disk:summary,
			rightWidgets: Array([winBtn]),
			drawTopBorder: true,
			drawBottomBorder: false
		);
		return Column(
			flexFlags: Array([true, false]),
			children: Array([framed, footer])
		);
	}
}
