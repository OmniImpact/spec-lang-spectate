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
	TextEmitter is cpuWindowLabel;

	## Emits the text inside the history window popover input.
	TextEmitter is cpuWindowInput;

	## Emits whether the history-window popover is open.
	BoolEmitter is cpuPopoverOpen;

	## Emits whether the bottom third displays the per-core bar chart.
	BoolEmitter is showCoreBars;

	## Emits whether the CPU temperature arc gauge is visible.
	BoolEmitter is showCpuTemp;

	## Emits `true` when the temperature gauge is shown alone (without core bars) and should center.
	BoolEmitter is centerTempGauge;

	## Emits the current CPU package temperature in °C (for arc fill and thresholds).
	FloatEmitter is cpuTempC;

	## Emits the formatted temperature label with unit (e.g. `'62.5°C'` or `'144.5°F'`).
	TextEmitter is cpuTempLabel;

	## Emits the formatted live CPU frequency label (e.g. `'3.4 GHz'`), falling back to `'Temperature'`.
	TextEmitter is cpuFreqLabel;

	## Emits whether the Swap usage arc gauge is visible beside the Memory chart.
	BoolEmitter is showSwap;

	## Emits current Swap usage percentage (`0.0..100.0`) for the Swap arc gauge.
	FloatEmitter is swapUsedPct;

	## Emits formatted used Swap text for the top of the gauge fraction (e.g. `'1.3 GB'`).
	TextEmitter is swapUsedLabel;

	## Emits formatted total Swap text for the bottom of the gauge fraction (e.g. `'8 GB'`).
	TextEmitter is swapTotalLabel;

	## Emits immutable per-core [ChartSeries] snapshots for the stacked-line chart.
	ListEmitter of ChartSeries is cpuSeries;

	## Emits immutable per-core CPU% snapshots (0.0..100.0) for the bar chart.
	ListEmitter of Float is cpuCoreBars;

	## Emits immutable stacked memory [ChartSeries] snapshots (`Used`, `Buffers`, `Cached` in GB).
	ListEmitter of ChartSeries is memorySeries;

	## Emits immutable GPU utilization [ChartSeries] snapshot (empty when no GPU is present).
	ListEmitter of ChartSeries is gpuUsageSeries;

	## Emits immutable GPU VRAM utilization [ChartSeries] snapshot (empty when no GPU is present).
	ListEmitter of ChartSeries is gpuMemorySeries;

	## Emits the stacked-chart upper Y bound (`coreCount * 100.0`, minimum `100.0`).
	FloatEmitter is maxStackedY;

	## Returns the active history window sample capacity.
	##
	## @return: Maximum number of retained samples per series.
	Function of Int is maxSamples();

	## Emits the OS name footer text.
	TextEmitter is cpuSummary;

	## Emits the CPU chart title including model name and core count.
	TextEmitter is cpuTitle;

	## Emits the memory chart title including total RAM in GB.
	TextEmitter is memoryTitle;

	## Emits the memory chart upper Y bound in GB (minimum `1.0`).
	FloatEmitter is memoryMaxGb;

	## Emits the GPU usage chart title including GPU model name.
	TextEmitter is gpuUsageTitle;

	## Emits the GPU memory chart title including total VRAM size.
	TextEmitter is gpuMemoryTitle;

	## Emits the GPU memory chart upper Y bound in GB (minimum `1.0`).
	FloatEmitter is gpuMemoryMaxGb;

	## Returns the pre-loaded SVG markup for the per-core bars toggle icon.
	##
	## @return: SVG source string.
	Function of String is coreBarsIcon();

	## Returns the pre-loaded SVG markup for the CPU temperature toggle icon.
	##
	## @return: SVG source string.
	Function of String is flameIcon();

	## Returns the pre-loaded SVG markup for the Swap gauge toggle icon.
	##
	## @return: SVG source string.
	Function of String is swapIcon();

	## Toggles the history-window duration popover.
	Function is toggleWindowPopover();

	## Closes the history-window duration popover.
	Function is closeWindowPopover();

	## Updates the editable text in the history-window popover.
	##
	## @param raw: Raw text entered by the user.
	Function is onWindowInputChange(String is raw);

	## Parses and applies the requested history window in seconds, closing the popover.
	##
	## @param raw: Raw seconds string to parse and clamp to `5..3600`.
	Function is applyWindowSeconds(String is raw);

	## Applies the current [cpuWindowInput] text as the history window and closes the popover.
	Function is applyPendingWindowSeconds();

	## Toggles the per-core bar chart in the bottom third of the CPU chart area.
	Function is toggleCoreBars();

	## Toggles the CPU temperature arc gauge visibility.
	Function is toggleCpuTemp();

	## Toggles the CPU temperature display unit between Celsius and Fahrenheit.
	Function is toggleTempUnit();

	## Toggles the Swap usage arc gauge visibility beside the Memory chart.
	Function is toggleSwap();
}
