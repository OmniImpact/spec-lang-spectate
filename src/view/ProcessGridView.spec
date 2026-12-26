#! Package specLangSpectate:view
#! Pure declarative Process Grid tab view.

## Builds the Process Grid page bound to [IProcessCoordinator].
Class is ProcessGridView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Column, Node, ZStack]],
		['base', 'wardrobe', TableView],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessCoordinator],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', [ProcessConfirmOverlay, ProcessFooterView]]
	];

	## Returns the Process Grid tab page bound declaratively to [proc].
	##
	## @param proc: Process coordination contract supplying grid rows, selection, and footer actions.
	## @return: Declarative Process Grid [Node] tree.
	held Function of Node is build(IProcessCoordinator is proc){
		local Node is table: TableView(
			columns: Array([
				MonitorLabels:PID, MonitorLabels:NAME, MonitorLabels:USER, MonitorLabels:GROUP,
				MonitorLabels:PPID, MonitorLabels:CPU, MonitorLabels:MEMORY
			]),
			tableRowsEmitter: proc:processGridRows,
			expand: true,
			flexCol: 1,
			linkCol: 1,
			sortable: true,
			autoSort: true,
			onSelectKey: proc:onGridKeySelect,
			onActivateKey: proc:onGridKeyOpen,
			onBadgeClickKey: proc:onGridKeyBadgeClick
		);
		local Node is stacked: ZStack(
			children: Array([
				table,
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
