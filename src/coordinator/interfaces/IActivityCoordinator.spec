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
	##
	## @return: Reactive text emitter of the formatted window duration.
	Function of TextEmitter is cpuWindowLabel();

	## Emits the text inside the history window popover input.
	##
	## @return: Reactive text emitter of the editable seconds input.
	Function of TextEmitter is cpuWindowInput();

	## Emits whether the history-window popover is open.
	##
	## @return: Reactive boolean emitter for popover visibility.
	Function of BoolEmitter is cpuPopoverOpen();

	## Emits whether the bottom third displays the per-core bar chart.
	##
	## @return: Reactive boolean emitter for per-core bar visibility.
	Function of BoolEmitter is showCoreBars();

	## Emits whether the CPU temperature arc gauge is visible.
	##
	## @return: Reactive boolean emitter for temperature gauge visibility.
	Function of BoolEmitter is showCpuTemp();

	## Emits `true` when the temperature gauge is shown alone (without core bars) and should center.
	##
	## @return: Reactive boolean emitter for centered gauge layout.
	Function of BoolEmitter is centerTempGauge();

	## Emits the current CPU package temperature in °C (for arc fill and thresholds).
	##
	## @return: Reactive float emitter of CPU temperature in Celsius.
	Function of FloatEmitter is cpuTempC();

	## Emits the formatted temperature label with unit (e.g. `'62.5°C'` or `'144.5°F'`).
	##
	## @return: Reactive text emitter of the formatted temperature.
	Function of TextEmitter is cpuTempLabel();

	## Emits the formatted live CPU frequency label (e.g. `'3.4 GHz'`), falling back to `'Temperature'`.
	##
	## @return: Reactive text emitter for the temperature gauge bottom label.
	Function of TextEmitter is cpuFreqLabel();

	## Emits whether the Swap usage arc gauge is visible beside the Memory chart.
	##
	## @return: Reactive boolean emitter for Swap gauge visibility.
	Function of BoolEmitter is showSwap();

	## Emits current Swap usage percentage (`0.0..100.0`) for the Swap arc gauge.
	##
	## @return: Reactive float emitter of Swap fill percentage.
	Function of FloatEmitter is swapUsedPct();

	## Emits formatted used Swap text for the top of the gauge fraction (e.g. `'1.3 GB'`).
	##
	## @return: Reactive text emitter of used Swap capacity.
	Function of TextEmitter is swapUsedLabel();

	## Emits formatted total Swap text for the bottom of the gauge fraction (e.g. `'8 GB'`).
	##
	## @return: Reactive text emitter of total Swap capacity.
	Function of TextEmitter is swapTotalLabel();

	## Emits immutable per-core [ChartSeries] snapshots for the stacked-line chart.
	##
	## @return: Reactive list emitter of per-core CPU series.
	Function of ListEmitter of ChartSeries is cpuSeries();

	## Emits immutable per-core CPU% snapshots (0.0..100.0) for the bar chart.
	##
	## @return: Reactive list emitter of per-core CPU percentages.
	Function of ListEmitter of Float is cpuCoreBars();

	## Emits immutable stacked memory [ChartSeries] snapshots (`Used`, `Buffers`, `Cached` in GB).
	##
	## @return: Reactive list emitter of stacked memory series.
	Function of ListEmitter of ChartSeries is memorySeries();

	## Emits immutable GPU utilization [ChartSeries] snapshot (empty when no GPU is present).
	##
	## @return: Reactive list emitter of GPU utilization series.
	Function of ListEmitter of ChartSeries is gpuUsageSeries();

	## Emits immutable GPU VRAM utilization [ChartSeries] snapshot (empty when no GPU is present).
	##
	## @return: Reactive list emitter of GPU memory series.
	Function of ListEmitter of ChartSeries is gpuMemorySeries();

	## Emits the stacked-chart upper Y bound (`coreCount * 100.0`, minimum `100.0`).
	##
	## @return: Reactive float emitter for the CPU stacked Y ceiling.
	Function of FloatEmitter is maxStackedY();

	## Returns the active history window sample capacity.
	##
	## @return: Maximum number of retained samples per series.
	Function of Int is maxSamples();

	## Emits the OS name footer text.
	##
	## @return: Reactive text emitter of the host OS label.
	Function of TextEmitter is cpuSummary();

	## Emits the CPU chart title including model name and core count.
	##
	## @return: Reactive text emitter of the CPU GroupBox title.
	Function of TextEmitter is cpuTitle();

	## Emits the memory chart title including total RAM in GB.
	##
	## @return: Reactive text emitter of the Memory GroupBox title.
	Function of TextEmitter is memoryTitle();

	## Emits the memory chart upper Y bound in GB (minimum `1.0`).
	##
	## @return: Reactive float emitter of total memory in GB.
	Function of FloatEmitter is memoryMaxGb();

	## Emits the GPU usage chart title including GPU model name.
	##
	## @return: Reactive text emitter of the GPU usage GroupBox title.
	Function of TextEmitter is gpuUsageTitle();

	## Emits the GPU memory chart title including total VRAM size.
	##
	## @return: Reactive text emitter of the GPU memory GroupBox title.
	Function of TextEmitter is gpuMemoryTitle();

	## Emits the GPU memory chart upper Y bound in GB (minimum `1.0`).
	##
	## @return: Reactive float emitter of total VRAM in GB.
	Function of FloatEmitter is gpuMemoryMaxGb();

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
