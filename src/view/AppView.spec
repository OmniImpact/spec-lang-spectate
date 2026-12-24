#! Package specLangSpectate:view
#! Thin declarative root [SuitView] composing focused tab and status-bar sub-views.

## Root [SuitView] wired to [IShellCoordinator], [IProcessCoordinator], and [IDiskCoordinator].
Class of SuitView is AppView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'signal', SignalBag],
		['base', 'stitch', [Panel, SuitView, TabContainer]],
		['base', 'struct', Array],
		['base', 'suit', ISuitDialog],
		['base', 'suit', 'layout', [Column, Node, Padding]],
		['base', 'wardrobe', AboutDialog],
		['specLangSpectate', 'coordinator', 'interfaces', [IDiskCoordinator, IProcessCoordinator, IShellCoordinator]],
		['specLangSpectate', 'view', [DiskStatusView, ProcessGridView, ProcessTreeView, StatusBarView]]
	];

	IShellCoordinator is shell;
	IProcessCoordinator is proc;
	IDiskCoordinator is disk;
	local Array of ISuitDialog is appDialogs: Array();
	local SignalBag is bag: ();

	## Initializes [AppView] with its three narrow coordinator interfaces.
	replace Function is init(IShellCoordinator is shell, IProcessCoordinator is proc, IDiskCoordinator is disk){
		:shell: shell;
		:proc: proc;
		:disk: disk;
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
				Panel() as Node,
				DiskStatusView:build(disk: disk, bag: bag)
			])
		);
		return Column(
			flexFlags: Array([true, false]),
			children: Array([
				Padding(all: 6.0, child: tabs) as Node,
				StatusBarView:build(shell: shell, bag: bag)
			])
		);
	}

	## Returns the secondary dialogs managed by [AppView].
	replace Function of Array of ISuitDialog is dialogs(){ appDialogs }

	## Releases reactive view subscriptions when torn down.
	replace Function is onDestroy(){
		bag:clear();
	}
}
