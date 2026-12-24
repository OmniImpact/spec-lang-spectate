#! Package specLangSpectate:model
#! Display cells and numeric sort keys for a single Process Grid row.

## Row payload emitted to the Process Grid [TableView].
Class is ProcessGridRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'struct', Array]
	];

	Array of String is cells: Array();
	Int is pid: 0;
	Int is ppid: 0;
	Int is cpuTenths: 0;
	Int is memKb: 0;
	Int is rowTintKind: 0;
}
