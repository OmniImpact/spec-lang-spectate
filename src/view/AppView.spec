#! Package specLangSpectate:view
#! Thin declarative root [SuitView] composing focused tab and status-bar sub-views.

## Root [SuitView] wired to narrow coordinator interfaces and View-layer adapters.
Class of SuitView is AppView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'stitch', [SuitView, TabContainer]],
		['base', 'struct', Array],
		['base', 'suit', ISuitDialog],
		['base', 'suit', 'layout', [Column, Node, Padding]],
		['base', 'wardrobe', AboutDialog],
		['specLangSpectate', 'adapter', [ChartUiAdapter, ProcessUiAdapter]],
		['specLangSpectate', 'coordinator', 'interfaces', [
			IActivityCoordinator, IDiskCoordinator, IProcessCoordinator, IShellCoordinator, ISystemNetworkCoordinator
		]],
		['specLangSpectate', 'view', [
			ActivityMonitorView, DiskStatusView, ProcessGridView, ProcessTreeView, StatusBarView, SystemNetworkView, ViewChrome
		]]
	];

	## Shell coordination contract (tabs, refresh rate, theme, About dialog).
	IShellCoordinator is shell;
	## Process coordination contract (Process Tree, Process Grid, filters, actions).
	IProcessCoordinator is proc;
	## View-layer adapter bridging [IProcessCoordinator] to `base:wardrobe` widgets.
	ProcessUiAdapter is procUi;
	## Disk coordination contract (partition cards, I/O cards, summary).
	IDiskCoordinator is disk;
	## Activity Monitor coordination contract (CPU, Memory, GPU, temperature charts).
	IActivityCoordinator is activity;
	## System & Network coordination contract (host details, RX/TX chart, interfaces).
	ISystemNetworkCoordinator is sysNet;
	## View-layer adapter mapping [ChartSeriesData] emitters to styled `base:chart:ChartSeries`.
	ChartUiAdapter is charts;

	## Initializes [AppView] with its five narrow coordinator interfaces and View adapters.
	##
	## @param shell: Shell coordination contract.
	## @param proc: Process coordination contract.
	## @param procUi: Process UI adapter mapping pure rows/notices to wardrobe widgets.
	## @param disk: Disk Status coordination contract.
	## @param activity: Activity Monitor coordination contract.
	## @param sysNet: System & Network coordination contract.
	## @param charts: Chart UI adapter mapping pure series data to `ChartSeries`.
	replace Function is init(
		IShellCoordinator is shell,
		IProcessCoordinator is proc,
		ProcessUiAdapter is procUi,
		IDiskCoordinator is disk,
		IActivityCoordinator is activity,
		ISystemNetworkCoordinator is sysNet,
		ChartUiAdapter is charts
	){
		:shell: shell;
		:proc: proc;
		:procUi: procUi;
		:disk: disk;
		:activity: activity;
		:sysNet: sysNet;
		:charts: charts;
	}

	## Builds and returns the root widget tree wrapped in a global [Tooltip] overlay.
	##
	## @return: Root [Node] for the application window.
	replace Function of Node is onCreate(){
		local TabContainer is tabs: (
			titlesEmitter: shell:tabTitles,
			selectedIndex: shell:selectedTab,
			onTabChange: shell:onTabChange,
			pages: Array([
				ProcessTreeView:build(proc: proc, procUi: procUi),
				ProcessGridView:build(proc: proc, procUi: procUi),
				ActivityMonitorView:build(activity: activity, charts: charts),
				DiskStatusView:build(disk: disk, charts: charts),
				SystemNetworkView:build(sysNet: sysNet, charts: charts)
			])
		);
		local Node is body: Column(
			flexFlags: Array([true, false]),
			children: Array([
				Padding(all: 6.0, child: tabs) as Node,
				StatusBarView:build(shell: shell)
			])
		);
		return ViewChrome:withTooltips(root: body);
	}

	## Returns the secondary dialogs managed by [AppView].
	##
	## @return: List of [ISuitDialog] instances (currently [AboutDialog]).
	replace Function of Array of ISuitDialog is dialogs(){
		return Array([AboutDialog(open: shell:aboutOpen) as ISuitDialog]);
	}
}
