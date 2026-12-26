#! Package specLangSpectate:view
#! Pure declarative Process Tree tab view.

## Builds the Process Tree page bound to [IProcessCoordinator].
Class is ProcessTreeView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Column, Node, ZStack]],
		['base', 'wardrobe', TreeView],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessCoordinator],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', [ProcessConfirmOverlay, ProcessFooterView]]
	];

	## Returns the Process Tree tab page bound declaratively to [proc].
	##
	## @param proc: Process coordination contract supplying tree roots, toggle/select, and footer actions.
	## @return: Declarative Process Tree [Node] tree.
	held Function of Node is build(IProcessCoordinator is proc){
		local Node is tree: TreeView(
			rootsEmitter: proc:processTreeRoots,
			columnHeaders: Array([MonitorLabels:PROCESS, MonitorLabels:USER, MonitorLabels:GROUP, MonitorLabels:PID]),
			showColumnLeaders: true,
			showBorder: true,
			showBackground: true,
			autoFitOnResize: true,
			underlineLeaves: true,
			underlineActivatable: true,
			onToggle: proc:onTreeNodeToggle,
			onSelect: proc:onTreeNodeSelect,
			onActivate: proc:onTreeNodeOpen,
			onLeafClick: proc:onTreeNodeOpen,
			onBadgeClick: proc:onTreeBadgeClick
		);
		local Node is stacked: ZStack(
			children: Array([
				tree,
				ProcessConfirmOverlay:build(proc: proc)
			])
		);
		return Column(
			flexFlags: Array([true, false, false]),
			children: Array([
				stacked,
				ProcessFooterView:summaryBar(proc: proc),
				ProcessFooterView:actionBar(proc: proc)
			])
		);
	}
}
