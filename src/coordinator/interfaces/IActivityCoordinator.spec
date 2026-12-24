#! Package specLangSpectate:coordinator:interfaces
#! Narrow capability contract for the Activity Monitor tab.

## Drives the reactive CPU, Memory, GPU, and temperature charts, history window, and toggles.
Interface is IActivityCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'chart', ChartSeries],
		['base', 'signal', [BoolEmitter, FloatEmitter, ListEmitter, TextEmitter]]
	];

	## Emits the active history window button label (e.g. `'30s'`).
	Function of TextEmitter is cpuWindowLabel();

	## Emits the text inside the history window popover input.
	Function of TextEmitter is cpuWindowInput();

	## Emits whether the history-window popover is open.
	Function of BoolEmitter is cpuPopoverOpen();

	## Emits whether the bottom third displays the per-core bar chart.
	Function of BoolEmitter is showCoreBars();

	## Emits whether the CPU temperature arc gauge is visible.
	Function of BoolEmitter is showCpuTemp();

	## Emits `true` when the temperature gauge is shown alone (without core bars) and should center.
	Function of BoolEmitter is centerTempGauge();

	## Emits the current CPU package temperature in °C (for arc fill and thresholds).
	Function of FloatEmitter is cpuTempC();

	## Emits the formatted integer temperature label with unit (e.g. `'62°C'` or `'144°F'`).
	Function of TextEmitter is cpuTempLabel();

	## Emits immutable per-core [ChartSeries] snapshots for the stacked-line chart.
	Function of ListEmitter of ChartSeries is cpuSeries();

	## Emits immutable per-core CPU% snapshots (0.0..100.0) for the bar chart.
	Function of ListEmitter of Float is cpuCoreBars();

	## Emits immutable stacked memory [ChartSeries] snapshots (`Used`, `Buffers`, `Cached` as %).
	Function of ListEmitter of ChartSeries is memorySeries();

	## Emits immutable GPU utilization [ChartSeries] snapshot (empty when no GPU is present).
	Function of ListEmitter of ChartSeries is gpuUsageSeries();

	## Emits immutable GPU VRAM utilization [ChartSeries] snapshot (empty when no GPU is present).
	Function of ListEmitter of ChartSeries is gpuMemorySeries();

	## Emits the stacked-chart upper Y bound (`coreCount * 100.0`, minimum `100.0`).
	Function of FloatEmitter is maxStackedY();

	## Returns the active history window sample capacity.
	Function of Int is maxSamples();

	## Emits the live CPU summary footer text.
	Function of TextEmitter is cpuSummary();

	## Emits the CPU chart title including model name and core count.
	Function of TextEmitter is cpuTitle();

	## Emits the memory chart title including total RAM in GB.
	Function of TextEmitter is memoryTitle();

	## Emits the memory chart upper Y bound in GB (minimum `1.0`).
	Function of FloatEmitter is memoryMaxGb();

	## Emits the GPU usage chart title including GPU model name.
	Function of TextEmitter is gpuUsageTitle();

	## Emits the GPU memory chart title including total VRAM size.
	Function of TextEmitter is gpuMemoryTitle();

	## Emits the GPU memory chart upper Y bound in GB (minimum `1.0`).
	Function of FloatEmitter is gpuMemoryMaxGb();

	## Toggles the history-window duration popover.
	Function is toggleWindowPopover();

	## Closes the history-window duration popover.
	Function is closeWindowPopover();

	## Updates the editable text in the history-window popover.
	Function is onWindowInputChange(String is raw);

	## Parses and applies the requested history window in seconds, closing the popover.
	Function is applyWindowSeconds(String is raw);

	## Applies the current [cpuWindowInput] text as the history window and closes the popover.
	Function is applyPendingWindowSeconds();

	## Toggles the per-core bar chart in the bottom third of the CPU chart area.
	Function is toggleCoreBars();

	## Toggles the CPU temperature arc gauge visibility.
	Function is toggleCpuTemp();

	## Toggles the CPU temperature display unit between Celsius and Fahrenheit.
	Function is toggleTempUnit();
}
