#! Package specLangSpectate:view
#! Pure declarative Process Grid tab view.

## Builds the Process Grid page bound to [IProcessCoordinator] and [ProcessUiAdapter].
Class is ProcessGridView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Column, Node, ZStack]],
		['base', 'wardrobe', TableView],
		['specLangSpectate', 'adapter', ProcessUiAdapter],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessCoordinator],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', [ProcessConfirmOverlay, ProcessFooterView]]
	];

	## Returns the Process Grid tab page bound declaratively to [proc] and [procUi].
	##
	## @param proc: Process coordination contract supplying selection and footer actions.
	## @param procUi: View adapter supplying mapped `TableRow` emitter.
	## @return: Declarative Process Grid [Node] tree.
	held Function of Node is build(IProcessCoordinator is proc, ProcessUiAdapter is procUi){
		local Node is table: TableView(
			columns: Array([
				MonitorLabels:PID, MonitorLabels:NAME, MonitorLabels:USER, MonitorLabels:GROUP,
				MonitorLabels:PPID, MonitorLabels:CPU, MonitorLabels:MEMORY
			]),
			tableRowsEmitter: procUi:gridRows,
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
