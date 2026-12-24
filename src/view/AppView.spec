#! Package specLangSpectate:view
#! Thin declarative root [SuitView] composing focused tab and status-bar sub-views.

## Root [SuitView] wired to [IShellCoordinator], [IProcessCoordinator], [IDiskCoordinator], and [IActivityCoordinator].
Class of SuitView is AppView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'signal', SignalBag],
		['base', 'stitch', [SuitView, TabContainer, Tooltip]],
		['base', 'struct', Array],
		['base', 'suit', ISuitDialog],
		['base', 'suit', 'layout', [Column, Node, Padding, ZStack]],
		['base', 'wardrobe', AboutDialog],
		['specLangSpectate', 'coordinator', 'interfaces', [IActivityCoordinator, IDiskCoordinator, IProcessCoordinator, IShellCoordinator]],
		['specLangSpectate', 'view', [ActivityMonitorView, DiskStatusView, ProcessGridView, ProcessTreeView, StatusBarView]]
	];

	IShellCoordinator is shell;
	IProcessCoordinator is proc;
	IDiskCoordinator is disk;
	IActivityCoordinator is activity;
	local Array of ISuitDialog is appDialogs: Array();
	local SignalBag is bag: ();

	## Initializes [AppView] with its four narrow coordinator interfaces.
	replace Function is init(
		IShellCoordinator is shell,
		IProcessCoordinator is proc,
		IDiskCoordinator is disk,
		IActivityCoordinator is activity
	){
		:shell: shell;
		:proc: proc;
		:disk: disk;
		:activity: activity;
		appDialogs:add(item: AboutDialog(open: shell:aboutOpen()));
	}

	## Builds and returns the root widget tree.
	replace Function of Node is onCreate(){
		local TabContainer is tabs: (
			titlesEmitter: shell:tabTitles(),
			selectedIndex: shell:selectedTab(),
			onTabChange: shell:onTabChange,
			pages: Array([
				ProcessTreeView:build(proc: proc, bag: bag),
				ProcessGridView:build(proc: proc, bag: bag),
				ActivityMonitorView:build(activity: activity),
				DiskStatusView:build(disk: disk, bag: bag)
			])
		);
		local Node is body: Column(
			flexFlags: Array([true, false]),
			children: Array([
				Padding(all: 6.0, child: tabs) as Node,
				StatusBarView:build(shell: shell, bag: bag)
			])
		);
		local Tooltip is tips: ();
		tips:setTarget(root: body);
		return ZStack(children: Array([body, tips as Node]));
	}

	## Returns the secondary dialogs managed by [AppView].
	replace Function of Array of ISuitDialog is dialogs(){ appDialogs }

	## Releases reactive view subscriptions when torn down.
	replace Function is onDestroy(){
		bag:clear();
	}
}
