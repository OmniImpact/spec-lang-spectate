#! Package specLangSpectate:view
#! Shared footer bars (statistics/filter + centered actions) for Process Tree and Process Grid.

## Builds the summary bar and OS-capability action bar bound to [IProcessCoordinator].
Class is ProcessFooterView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'stitch', [Bar, Label, SelectDropdown, TextInput]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Column, Node, ZStack]],
		['specLangSpectate', 'adapter', ProcessUiAdapter],
		['specLangSpectate', 'coordinator', 'interfaces', [IProcessActionCapabilities, IProcessCoordinator]],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', [IconButton, ProcessConfirmOverlay]]
	];

	## Returns the statistics, User/System filter dropdown, and fuzzy search [Bar].
	##
	## @param proc: Process coordination contract supplying reactive filter and summary emitters.
	## @return: Declarative summary [Bar] node.
	held Function of Node is summaryBar(IProcessCoordinator is proc){
		return Bar(
			leftWidgets: Array([
				SelectDropdown(
					optionsEmitter: proc:processFilterOptions,
					selectedIndex: proc:processFilterIndex,
					compact: true,
					tooltip: MonitorLabels:TIP_PROC_FILTER,
					onSelect: proc:onProcessFilterChange
				) as Node,
				Label(text: proc:processSummary) as Node
			]),
			rightWidgets: Array([
				TextInput(
					text: proc:searchQuery,
					focused: proc:searchFocused,
					placeholder: MonitorLabels:FILTER_PLACEHOLDER,
					clearable: true,
					minWidthPt: 100.0,
					maxWidthPt: 170.0,
					heightPt: 18.0,
					tooltip: MonitorLabels:TIP_PROC_SEARCH,
					onChange: proc:onSearchQueryChange
				) as Node
			]),
			drawTopBorder: true,
			drawBottomBorder: false
		);
	}

	## Returns the centered OS-aware process management action [Bar].
	##
	## @param proc: Process coordination contract supplying OS action visibility, icons, and intents.
	## @return: Declarative action [Bar] node.
	held Function of Node is actionBar(IProcessCoordinator is proc){
		local IProcessActionCapabilities is acts: proc:actions();
		return Bar(
			centerWidgets: Array([
				IconButton:make(
					svg: acts:pauseIcon(),
					label: MonitorLabels:PAUSE,
					tooltip: MonitorLabels:PAUSE,
					visible: acts:canPause(),
					onClick: proc:pauseSelected
				),
				IconButton:make(
					svg: acts:resumeIcon(),
					label: MonitorLabels:RESUME,
					tooltip: MonitorLabels:RESUME,
					visible: acts:canResume(),
					onClick: proc:resumeSelected
				),
				IconButton:make(
					svg: acts:interruptIcon(),
					label: MonitorLabels:INTERRUPT,
					tooltip: MonitorLabels:INTERRUPT,
					visible: acts:canInterrupt(),
					onClick: proc:interruptSelected
				),
				IconButton:make(
					svg: acts:reloadIcon(),
					label: MonitorLabels:RELOAD,
					tooltip: MonitorLabels:RELOAD,
					visible: acts:canReload(),
					onClick: proc:reloadSelected
				),
				IconButton:make(
					svg: acts:terminateIcon(),
					label: MonitorLabels:TERMINATE,
					tooltip: MonitorLabels:TERMINATE,
					visible: acts:canTerminate(),
					onClick: proc:terminateSelected
				),
				IconButton:make(
					svg: acts:killIcon(),
					label: MonitorLabels:KILL,
					tooltip: MonitorLabels:KILL,
					visible: acts:canKill(),
					onClick: proc:killSelected
				)
			]),
			drawTopBorder: true,
			drawBottomBorder: false
		);
	}

	## Wraps [content] with the confirmation overlay, summary bar, and action bar shared by process tabs.
	held Function of Node is wrapPage(IProcessCoordinator is proc, ProcessUiAdapter is procUi, Node is content){
		local Node is stacked: ZStack(
			children: Array([
				content,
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
