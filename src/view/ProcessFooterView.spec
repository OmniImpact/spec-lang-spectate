#! Package specLangSpectate:view
#! Shared footer bars (statistics/filter + centered actions) for Process Tree and Process Grid.

## Builds the summary bar and OS-capability action bar bound to [IProcessCoordinator].
Class is ProcessFooterView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'stitch', [Bar, Label, SelectDropdown, TextInput]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', Node],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessCoordinator],
		['specLangSpectate', 'view', IconButton]
	];

	## Returns the statistics, User/System filter dropdown, and fuzzy search [Bar].
	##
	## @param proc: Process coordination contract supplying reactive filter and summary emitters.
	## @return: Declarative summary [Bar] node.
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
	##
	## @param proc: Process coordination contract supplying OS action visibility, icons, and intents.
	## @return: Declarative action [Bar] node.
	held Function of Node is actionBar(IProcessCoordinator is proc){
		return Bar(
			centerWidgets: Array([
				IconButton:make(
					svg: proc:pauseIcon(),
					label: 'Pause',
					tooltip: 'Pause',
					visible: proc:canPause(),
					onClick: proc:pauseSelected
				),
				IconButton:make(
					svg: proc:resumeIcon(),
					label: 'Resume',
					tooltip: 'Resume',
					visible: proc:canResume(),
					onClick: proc:resumeSelected
				),
				IconButton:make(
					svg: proc:interruptIcon(),
					label: 'Interrupt',
					tooltip: 'Interrupt',
					visible: proc:canInterrupt(),
					onClick: proc:interruptSelected
				),
				IconButton:make(
					svg: proc:reloadIcon(),
					label: 'Reload',
					tooltip: 'Reload',
					visible: proc:canReload(),
					onClick: proc:reloadSelected
				),
				IconButton:make(
					svg: proc:terminateIcon(),
					label: 'Terminate',
					tooltip: 'Terminate',
					visible: proc:canTerminate(),
					onClick: proc:terminateSelected
				),
				IconButton:make(
					svg: proc:killIcon(),
					label: 'Kill',
					tooltip: 'Kill',
					visible: proc:canKill(),
					onClick: proc:killSelected
				)
			]),
			drawTopBorder: true,
			drawBottomBorder: false
		);
	}
}
