#! Package specLangSpectate:view
#! Shared unstacked RX/TX network chart GroupBox used by System & Network and Interface Mini-Monitors.

## Builds a labeled RX/TX MB/s line chart with matching legend.
Class is NetworkChartBox{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'chart', [ChartColor, ChartLegend, ChartLegendItem, IChartLayer]],
		['base', 'chart', 'layer', 'graph', LineOverlapMode],
		['base', 'signal', [FloatEmitter, ListEmitter, TextEmitter]],
		['base', 'stitch', [Chart, GridLayer, GroupBox, LineLayer]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', Node],
		['specLangSpectate', 'adapter', ChartUiAdapter],
		['specLangSpectate', 'model', ChartSeriesData],
		['specLangSpectate', 'util', MonitorLabels]
	];

	## Returns a [GroupBox] containing an unstacked RX/TX MB/s [Chart] and color legend.
	held Function of Node is build(
		TextEmitter is title,
		ListEmitter of ChartSeriesData is series,
		FloatEmitter is maxMb,
		ChartUiAdapter is charts,
		Int is gridRows: 3,
		Int is gridCols: 6,
		Float is plotPadLeftPt: 54.0,
		Float is plotPadRightPt: 8.0,
		Float is plotPadTopPt: 6.0,
		Float is plotPadBottomPt: 6.0,
		Float is minHeightPt: 90.0
	){
		local Chart is netChart: (
			layers: Array([
				GridLayer(
					rows: gridRows, cols: gridCols, showBackground: true, showBorder: true,
					showYLabels: true, unitSuffix: MonitorLabels:UNIT_MB_S
				) as IChartLayer,
				LineLayer(
					series: charts:map(source: series, fillAlpha: 0),
					useSeriesColor: true,
					fillAlpha: 0,
					unitSuffix: MonitorLabels:UNIT_MB_S,
					overlapMode: LineOverlapMode:BLEND
				) as IChartLayer
			]),
			minY: 0.0,
			maxY: maxMb,
			plotPadLeftPt: plotPadLeftPt,
			plotPadRightPt: plotPadRightPt,
			plotPadTopPt: plotPadTopPt,
			plotPadBottomPt: plotPadBottomPt,
			minHeightPt: minHeightPt
		);
		local ChartLegend is legend: (items: Array([
			ChartLegendItem(label: MonitorLabels:RX, color: ChartColor:PASSIVE),
			ChartLegendItem(label: MonitorLabels:TX, color: ChartColor:ALERT)
		]));
		return GroupBox(
			title: title,
			titleTrailing: legend as Node,
			paddingPt: 6.0,
			child: netChart as Node
		);
	}
}
