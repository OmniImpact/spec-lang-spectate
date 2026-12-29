#! Package specLangSpectate:coordinator:interfaces
#! Narrow capability contract for a single mini per-process monitor window.

## Drives the compact Status (6 mini-charts) and Manage (metadata + actions) tabs and pin/opacity controls.
Interface of IMiniWindowChrome is IMiniMonitorCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'signal', [FloatEmitter, IntEmitter, ListEmitter, StringListEmitter, TextEmitter]],
		['specLangSpectate', 'coordinator', 'interfaces', [IMiniWindowChrome, IProcessActionCapabilities]],
		['specLangSpectate', 'model', [ChartSeriesData, MiniProcessCardRow]]
	];

	## Emits the tab titles (`['Status', 'Manage']`).
	StringListEmitter is tabTitles;

	## Emits the active tab index (`0` = Status, `1` = Manage).
	IntEmitter is selectedTab;

	## Emits CPU% series for the Status tab.
	ListEmitter of ChartSeriesData is cpuSeries;

	## Emits Memory series for the Status tab (scaled in MB or GB to match [memUnit]).
	ListEmitter of ChartSeriesData is memSeries;

	## Emits the Memory chart Y ceiling (in MB or GB to match [memUnit]).
	FloatEmitter is memMax;

	## Emits the Memory chart unit suffix (`' MB'` or `' GB'`).
	TextEmitter is memUnit;

	## Emits effective GPU% series (per-PID when available, otherwise system fallback).
	ListEmitter of ChartSeriesData is gpuSeries;

	## Emits system GPU memory series (GB) for the Status tab.
	ListEmitter of ChartSeriesData is gpuMemorySeries;

	## Emits system GPU memory Y ceiling in GB.
	FloatEmitter is gpuMemoryMaxGb;

	## Emits system Network RX/TX series (MB/s) for the Status tab.
	ListEmitter of ChartSeriesData is netSeries;

	## Emits system Network Y ceiling in MB/s.
	FloatEmitter is netMaxMb;

	## Emits I/O Read/Write MB/s series for the Status tab.
	ListEmitter of ChartSeriesData is ioSeries;

	## Emits the I/O chart Y ceiling in MB/s.
	FloatEmitter is ioMaxMb;

	## Emits CPU chart title including latest percentage.
	TextEmitter is cpuTitle;

	## Emits Memory chart title including latest value.
	TextEmitter is memTitle;

	## Emits GPU chart title (`'GPU'` for per-PID, `'GPU (Total)'` when falling back to system).
	TextEmitter is gpuTitle;

	## Returns OS action capability flags and icon SVG markup for the Manage tab.
	Function of IProcessActionCapabilities is actions();

	## Switches the active mini-monitor tab.
	Function is onTabChange(Int is idx);

	## Emits formatted process detail cards for the vertically scrollable Manage tab.
	ListEmitter of MiniProcessCardRow is detailCards;

	## Dispatches process-control actions on the selected process card PID.
	Function is pauseProcess();
	Function is resumeProcess();
	Function is interruptProcess();
	Function is reloadProcess();
	Function is terminateProcess();
	Function is killProcess();
}
