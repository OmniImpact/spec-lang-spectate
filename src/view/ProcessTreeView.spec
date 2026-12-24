#! Package specLangSpectate:view
#! Pure declarative Process Tree tab view.

## Builds the Process Tree page bound to [IProcessCoordinator].
Class is ProcessTreeView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'signal', SignalBag],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Column, Node, ZStack]],
		['base', 'wardrobe', TreeView],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessCoordinator],
		['specLangSpectate', 'view', [ProcessConfirmOverlay, ProcessFooterView]]
	];

	## Returns the Process Tree tab page bound declaratively to [proc].
	held Function of Node is build(IProcessCoordinator is proc, SignalBag is bag){
		local Node is tree: TreeView(
			rootsEmitter: proc:processTreeRoots(),
			columnHeaders: Array(['Process', 'User', 'Group', 'PID']),
			showColumnLeaders: true,
			showBorder: true,
			showBackground: true,
			autoFitOnResize: true,
			onToggle: proc:onTreeNodeToggle,
			onSelect: proc:onTreeNodeSelect
		);
		local Node is stacked: ZStack(
			children: Array([
				tree,
				ProcessConfirmOverlay:build(proc: proc, bag: bag, slotPrefix: 'treeToast')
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
