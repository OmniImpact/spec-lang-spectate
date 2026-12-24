#! Package specLangSpectate:view
#! Thin declarative root [SuitView] composing focused tab and status-bar sub-views.

## Root [SuitView] wired to [IShellCoordinator], [IProcessCoordinator], [IDiskCoordinator], and [IActivityCoordinator].
Class of SuitView is AppView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'stitch', [SuitView, TabContainer, Tooltip]],
		['base', 'struct', Array],
		['base', 'suit', ISuitDialog],
		['base', 'suit', 'layout', [Column, Node, Padding, ZStack]],
		['base', 'wardrobe', AboutDialog],
		['specLangSpectate', 'coordinator', 'interfaces', [
			IActivityCoordinator, IDiskCoordinator, IProcessCoordinator, IShellCoordinator, ISystemNetworkCoordinator
		]],
		['specLangSpectate', 'view', [
			ActivityMonitorView, DiskStatusView, ProcessGridView, ProcessTreeView, StatusBarView, SystemNetworkView
		]]
	];

	## Shell coordination contract (tabs, refresh rate, theme, About dialog).
	IShellCoordinator is shell;
	## Process coordination contract (Process Tree, Process Grid, filters, actions).
	IProcessCoordinator is proc;
	## Disk coordination contract (partition cards, I/O cards, summary).
	IDiskCoordinator is disk;
	## Activity Monitor coordination contract (CPU, Memory, GPU, temperature charts).
	IActivityCoordinator is activity;
	## System & Network coordination contract (host details, RX/TX chart, interfaces).
	ISystemNetworkCoordinator is sysNet;
	local Array of ISuitDialog is appDialogs: Array();

	## Initializes [AppView] with its five narrow coordinator interfaces.
	##
	## @param shell: Shell coordination contract.
	## @param proc: Process coordination contract.
	## @param disk: Disk Status coordination contract.
	## @param activity: Activity Monitor coordination contract.
	## @param sysNet: System & Network coordination contract.
	replace Function is init(
		IShellCoordinator is shell,
		IProcessCoordinator is proc,
		IDiskCoordinator is disk,
		IActivityCoordinator is activity,
		ISystemNetworkCoordinator is sysNet
	){
		:shell: shell;
		:proc: proc;
		:disk: disk;
		:activity: activity;
		:sysNet: sysNet;
		appDialogs:add(item: AboutDialog(open: shell:aboutOpen()));
	}

	## Builds and returns the root widget tree wrapped in a global [Tooltip] overlay.
	##
	## @return: Root [Node] for the application window.
	replace Function of Node is onCreate(){
		local TabContainer is tabs: (
			titlesEmitter: shell:tabTitles(),
			selectedIndex: shell:selectedTab(),
			onTabChange: shell:onTabChange,
			pages: Array([
				ProcessTreeView:build(proc: proc),
				ProcessGridView:build(proc: proc),
				ActivityMonitorView:build(activity: activity),
				DiskStatusView:build(disk: disk),
				SystemNetworkView:build(sysNet: sysNet)
			])
		);
		local Node is body: Column(
			flexFlags: Array([true, false]),
			children: Array([
				Padding(all: 6.0, child: tabs) as Node,
				StatusBarView:build(shell: shell)
			])
		);
		local Tooltip is tips: ();
		tips:setTarget(root: body);
		return ZStack(children: Array([body, tips as Node]));
	}

	## Returns the secondary dialogs managed by [AppView].
	##
	## @return: List of [ISuitDialog] instances (currently [AboutDialog]).
	replace Function of Array of ISuitDialog is dialogs(){ appDialogs }
}
