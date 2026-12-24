#! Package specLangSpectate:coordinator:interfaces
#! Narrow capability contract for a single mini per-process monitor window.

## Drives the compact Status (5 mini-charts) and Manage (metadata + actions) tabs and pin toggle.
Interface is IMiniMonitorCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'chart', ChartSeries],
		['base', 'signal', [BoolEmitter, FloatEmitter, IntEmitter, ListEmitter, StringListEmitter, TextEmitter]]
	];

	## Returns the window title (`"<name> (<pid>)"`).
	Function of String is windowTitle();

	## Emits the tab titles (`['Status', 'Manage']`).
	Function of StringListEmitter is tabTitles();

	## Emits the active tab index (`0` = Status, `1` = Manage).
	Function of IntEmitter is selectedTab();

	## Emits whether the mini-monitor window is pinned borderless on top and locked.
	Function of BoolEmitter is pinned();

	## Returns the SVG markup for the pin toggle button icon.
	Function of String is pinIcon();

	## Emits whether the opacity slider popover is open.
	Function of BoolEmitter is opacityOpen();

	## Emits the current window opacity percentage (`20.0..100.0`).
	Function of FloatEmitter is opacityPct();

	## Returns the SVG markup for the shaded-lens opacity button icon.
	Function of String is opacityIcon();

	## Emits CPU% series for the Status tab.
	Function of ListEmitter of ChartSeries is cpuSeries();

	## Emits Memory MB series for the Status tab.
	Function of ListEmitter of ChartSeries is memSeries();

	## Emits the Memory chart Y ceiling in MB.
	Function of FloatEmitter is memMaxMb();

	## Emits GPU% series for the Status tab.
	Function of ListEmitter of ChartSeries is gpuSeries();

	## Emits Network MB/s series for the Status tab (empty when unavailable).
	Function of ListEmitter of ChartSeries is netSeries();

	## Emits I/O Read/Write MB/s series for the Status tab.
	Function of ListEmitter of ChartSeries is ioSeries();

	## Emits the I/O chart Y ceiling in MB/s.
	Function of FloatEmitter is ioMaxMb();

	## Emits CPU chart title including latest percentage.
	Function of TextEmitter is cpuTitle();

	## Emits Memory chart title including latest MB.
	Function of TextEmitter is memTitle();

	## Emits GPU chart title (`'GPU'` for per-PID, `'GPU (Total)'` when falling back to system).
	Function of TextEmitter is gpuTitle();

	## Emits GPU availability flag.
	Function of BoolEmitter is hasGpu();

	## Emits `true` when GPU utilization is unavailable (controls `'N/A'` overlay).
	Function of BoolEmitter is noGpu();

	## Emits I/O availability flag.
	Function of BoolEmitter is hasIo();

	## Emits formatted process metadata labels for the Manage tab.
	Function of TextEmitter is pidLabel();
	Function of TextEmitter is ppidLabel();
	Function of TextEmitter is userGroupLabel();
	Function of TextEmitter is threadsLabel();
	Function of TextEmitter is handlesLabel();
	Function of TextEmitter is priorityLabel();
	Function of TextEmitter is exePathLabel();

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

	## Dispatches process-control actions on the monitored PID.
	Function is pauseProcess();
	Function is resumeProcess();
	Function is interruptProcess();
	Function is reloadProcess();
	Function is terminateProcess();
	Function is killProcess();
}
