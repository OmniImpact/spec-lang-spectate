#! Package specLangSpectate:model
#! Semantic role identifying a chart data series without rendering styling.

## Identifies how the View layer should style a [ChartSeriesData] series.
Enum is ChartSeriesRole{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	CPU_CORE,
	MEM_USED,
	MEM_BUFFERS,
	MEM_CACHED,
	GPU_USAGE,
	GPU_MEM,
	IO_READ,
	IO_WRITE,
	NET_RX,
	NET_TX
}
