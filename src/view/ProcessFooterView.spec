#! Package specLangSpectate:view
#! Shared footer bars (statistics/filter + centered actions) for Process Tree and Process Grid.

## Builds the summary bar and OS-capability action bar bound to [IProcessCoordinator].
Class is ProcessFooterView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'stitch', [Bar, Label, SelectDropdown, TextInput]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', Node],
		['base', 'sys', ProcessAction],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessCoordinator],
		['specLangSpectate', 'util', [MonitorIcons, ProcessActionMeta]],
		['specLangSpectate', 'view', IconButton]
	];

	## Returns the statistics + User/System filter + fuzzy search [Bar].
	held Function of Node is summaryBar(IProcessCoordinator is proc){
		return Bar(
			leftWidgets: Array([
				SelectDropdown(
					optionsEmitter: proc:processFilterOptions(),
					selectedIndex: proc:processFilterIndex(),
					compact: true,
					tooltip: 'Filter displayed processes',
					onSelect: proc:onProcessFilterChange
				) as Node,
				Label(text: proc:processSummary()) as Node
			]),
			rightWidgets: Array([
				TextInput(
					text: proc:searchQuery(),
					placeholder: 'Filter...',
					clearable: true,
					minWidthPt: 100.0,
					maxWidthPt: 170.0,
					heightPt: 18.0,
					tooltip: 'Filter processes by name, PID, or user (fuzzy)',
					onChange: proc:onSearchQueryChange
				) as Node
			]),
			drawTopBorder: true,
			drawBottomBorder: false
		);
	}

	## Returns the centered OS-aware process management action [Bar].
	held Function of Node is actionBar(IProcessCoordinator is proc){
		local Array of Node is btns: Array();
		local [ProcessAction] is actions: proc:supportedActions();
		times actions:length() { (Int is i)
			local ProcessAction is act: actions:get(index: i, default: ProcessAction:KILL);
			local String is lbl: ProcessActionMeta:label(action: act);
			btns:add(item: IconButton:make(
				svg: MonitorIcons:forProcessAction(action: act),
				label: lbl,
				tooltip: lbl,
				onClick: local Function(){
					proc:onProcessAction(action: act);
				}
			));
		}
		return Bar(
			centerWidgets: btns,
			drawTopBorder: true,
			drawBottomBorder: false
		);
	}
}
