#! Package specLangSpectate:coordinator:interfaces
#! Narrow capability contract for a single mini per-process monitor window.

## Drives the compact Status (6 mini-charts) and Manage (metadata + actions) tabs and pin/opacity controls.
Interface is IMiniMonitorCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, FloatEmitter, IntEmitter, ListEmitter, StringListEmitter, TextEmitter]],
		['specLangSpectate', 'model', [ChartSeriesData, MiniProcessCardRow]]
	];

	## Returns the window title (`"<name> (<pid>)"`).
	Function of String is windowTitle();

	## Emits the tab titles (`['Status', 'Manage']`).
	StringListEmitter is tabTitles;

	## Emits the active tab index (`0` = Status, `1` = Manage).
	IntEmitter is selectedTab;

	## Emits whether the opacity slider popover is open.
	BoolEmitter is opacityOpen;

	## Emits the current window opacity percentage (`20.0..100.0`).
	FloatEmitter is opacityPct;

	## Returns the SVG markup for the pin toggle button icon.
	Function of String is pinIcon();

	## Returns the SVG markup for the shaded-lens opacity button icon.
	Function of String is opacityIcon();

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
	Function of Boolean is canPause();
	Function of Boolean is canResume();
	Function of Boolean is canInterrupt();
	Function of Boolean is canReload();
	Function of Boolean is canTerminate();
	Function of Boolean is canKill();
	Function of String is pauseIcon();
	Function of String is resumeIcon();
	Function of String is interruptIcon();
	Function of String is reloadIcon();
	Function of String is terminateIcon();
	Function of String is killIcon();

	## Switches the active mini-monitor tab.
	Function is onTabChange(Int is idx);

	## Toggles pinned borderless always-on-top lock state.
	Function is togglePin();

	## Toggles the opacity slider popover visibility.
	Function is toggleOpacityPopover();

	## Applies a new window opacity percentage (`20.0..100.0`).
	Function is onOpacityChange(Float is pct);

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
