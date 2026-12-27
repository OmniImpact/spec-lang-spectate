#! Package specLangSpectate:view
#! Pure declarative Process Tree tab view.

## Builds the Process Tree page bound to [IProcessCoordinator] and [ProcessUiAdapter].
Class is ProcessTreeView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Column, Node, ZStack]],
		['base', 'wardrobe', TreeView],
		['specLangSpectate', 'adapter', ProcessUiAdapter],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessCoordinator],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', [ProcessConfirmOverlay, ProcessFooterView]]
	];

	## Returns the Process Tree tab page bound declaratively to [proc] and [procUi].
	##
	## @param proc: Process coordination contract supplying summary, filters, and footer actions.
	## @param procUi: View adapter supplying mapped `TreeNode` roots and callback adapters.
	## @return: Declarative Process Tree [Node] tree.
	held Function of Node is build(IProcessCoordinator is proc, ProcessUiAdapter is procUi){
		local Node is tree: TreeView(
			rootsEmitter: procUi:treeRoots,
			columnHeaders: Array([MonitorLabels:PROCESS, MonitorLabels:USER, MonitorLabels:GROUP, MonitorLabels:PID]),
			showColumnLeaders: true,
			showBorder: true,
			showBackground: true,
			autoFitOnResize: true,
			underlineLeaves: true,
			underlineActivatable: true,
			onToggle: procUi:onTreeToggle,
			onSelect: procUi:onTreeSelect,
			onActivate: procUi:onTreeOpen,
			onLeafClick: procUi:onTreeOpen,
			onBadgeClick: procUi:onTreeBadgeClick
		);
		local Node is stacked: ZStack(
			children: Array([
				tree,
				ProcessConfirmOverlay:build(proc: proc, procUi: procUi)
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
