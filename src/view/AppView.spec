#! Package specLangSpectate:view
#! Pure declarative CIMV view for spec-lang-spectate.

## Root [SuitView] bound to [IAppCoordinator].
Class of SuitView is AppView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'signal', [SignalBag, TextEmitter]],
		['base', 'struct', Array],
		['base', 'suit', ISuitDialog],
		['base', 'suit', 'layout', [Align, Column, Node, Padding, Row, ZStack]],
		['base', 'scrap', Button],
		['base', 'stitch', [Bar, Clickable, ImageSvg, Label, Panel, SelectDropdown, SuitView, TabContainer, TextInput]],
		['base', 'sys', ProcessAction],
		['base', 'wardrobe', [AboutDialog, TableView, Toast, TreeNode, TreeView]],
		['specLangSpectate', 'coordinator', 'interfaces', IAppCoordinator],
		['specLangSpectate', 'model', ProcessGridRow]
	];

	IAppCoordinator is coord;
	local Array of ISuitDialog is appDialogs: Array();
	local SignalBag is bag: ();
	local TableView is procTable: ();

	## Initializes [AppView] with [coord].
	replace Function is init(IAppCoordinator is coord){
		:coord: coord;
		appDialogs:add(item: AboutDialog(open: coord:aboutOpen()));
	}

	local Function of Node is iconButton(
		String | TextEmitter is svg,
		String | TextEmitter is label,
		String is tooltip,
		Function() is onClick
	){
		return Clickable(
			compact: true,
			tooltip: tooltip,
			onClick: onClick,
			child: Row(
				gapPt: 4.0,
				crossAlign: Align:CENTER,
				children: Array([
					ImageSvg(svg: svg, widthPt: 11.0, heightPt: 11.0, useTint: true) as Node,
					Label(text: label) as Node
				])
			)
		);
	}

	local Function is selectGridRow(Int is idx){
		if { idx >= 0 && idx < procTable:rows:length() } then {
			local Array of String is row: procTable:rows:get(index: idx);
			if { row:length() > 0 } then {
				local String is rawPid: row:get(index: 0, default: '');
				local Int is parsed: 0;
				local Int is k: 0;
				while { k < rawPid:length() } {
					local Int is b: rawPid:byteAt(index: k, default: 0);
					if { b >= 48 && b <= 57 } then {
						parsed: parsed * 10 + (b - 48);
					}
					k++;
				}
				coord:onGridPidSelect(pid: parsed);
			}
		}
	}

	local Function is applyGridRows(TableView is table, [ProcessGridRow] is rows){
		local Array of Array of String is cellRows: Array();
		times rows:length() { (Int is i)
			cellRows:add(item: rows:get(index: i, default: ProcessGridRow()):cells);
		}
		local Boolean is wasAuto: table:autoSort;
		table:autoSort: false;
		table:setRows(next: cellRows);
		times rows:length() { (Int is i)
			local ProcessGridRow is r: rows:get(index: i, default: ProcessGridRow());
			table:setCellSortNum(row: i, col: 0, num: r:pid);
			table:setCellSortNum(row: i, col: 4, num: r:ppid);
			table:setCellSortNum(row: i, col: 5, num: r:cpuTenths);
			table:setCellSortNum(row: i, col: 6, num: r:memKb);
			table:setRowTintKind(row: i, tintKind: r:rowTintKind);
		}
		table:autoSort: wasAuto;
		if { wasAuto && table:sortColumn >= 0 && table:sortColumn < table:columns:length() } then {
			table:sortByColumn(col: table:sortColumn, ascending: table:sortAscending);
		}
		table:invalidate();
	}

	local Function of Node is processSummaryBar(){
		Bar(
			leftWidgets: Array([
				SelectDropdown(
					optionsEmitter: coord:processFilterOptions(),
					selectedIndex: coord:processFilterIndex(),
					compact: true,
					tooltip: 'Filter displayed processes',
					onSelect: coord:onProcessFilterChange
				) as Node,
				Label(text: coord:processSummary()) as Node
			]),
			rightWidgets: Array([
				TextInput(
					text: coord:searchQuery(),
					placeholder: 'Filter...',
					clearable: true,
					minWidthPt: 100.0,
					maxWidthPt: 170.0,
					heightPt: 18.0,
					tooltip: 'Filter processes by name, PID, or user (fuzzy)',
					onChange: coord:onSearchQueryChange
				) as Node
			]),
			drawTopBorder: true,
			drawBottomBorder: false
		)
	}

	local Function of Node is processActionBar(){
		local Array of Node is btns: Array();
		local [ProcessAction] is actions: coord:supportedActions();
		times actions:length() { (Int is i)
			local ProcessAction is act: actions:get(index: i, default: ProcessAction:KILL);
			local String is lbl: coord:actionLabel(action: act);
			btns:add(item: iconButton(
				svg: coord:actionIconSvg(action: act),
				label: lbl,
				tooltip: lbl,
				onClick: local Function(){
					coord:onProcessAction(action: act);
				}
			));
		}
		return Bar(
			centerWidgets: btns,
			drawTopBorder: true,
			drawBottomBorder: false
		);
	}

	local Function of Node is buildConfirmOverlay(String is slotPrefix){
		local Button is confirmBtn: (
			label: coord:confirmActionLabel():current(),
			onClick: local Function(){
				coord:confirmPendingAction();
			}
		);
		local Button is cancelBtn: (
			label: 'Cancel',
			onClick: local Function(){
				coord:cancelPendingAction();
			}
		);
		local Toast is toast: (
			title: coord:confirmTitle():current(),
			message: coord:confirmMessage():current(),
			kind: coord:confirmKind():current(),
			visible: coord:confirmVisible():current(),
			showCloseButton: true,
			actions: Array([confirmBtn as Node, cancelBtn as Node]),
			onDismiss: local Function(){
				coord:cancelPendingAction();
			}
		);
		local Node is overlay: Column(
			visible: coord:confirmVisible(),
			flexFlags: Array([true, false]),
			children: Array([
				Node(),
				Padding(left: 8.0, right: 8.0, bottom: 8.0, child: toast) as Node
			])
		);
		bag:track(slot: "{{slotPrefix}}Vis", emitter: coord:confirmVisible(), collector: coord:confirmVisible():collect(
			onEmit: local Function(Boolean is vis){
				if { vis } then {
					confirmBtn:label: coord:confirmActionLabel():current();
					toast:show(
						title: coord:confirmTitle():current(),
						message: coord:confirmMessage():current(),
						kind: coord:confirmKind():current()
					);
				} else {
					toast:setVisible(next: false);
				}
				toast:invalidate();
			}
		));
		return overlay;
	}

	local Function of Node is processPageWithBars(Node is body, String is toastSlotPrefix){
		local Node is stacked: ZStack(
			children: Array([
				body,
				buildConfirmOverlay(slotPrefix: toastSlotPrefix)
			])
		);
		return Column(
			flexFlags: Array([true, false, false]),
			children: Array([
				stacked,
				processSummaryBar(),
				processActionBar()
			])
		);
	}

	## Builds and returns the root widget tree.
	replace Function of Node is onCreate(){
		local TreeView is procTree: (
			roots: Array(coord:processTreeRoots():current()),
			columnHeaders: Array(['Process', 'User', 'Group', 'PID']),
			showColumnLeaders: true,
			showBorder: true,
			showBackground: true,
			autoFitOnResize: true,
			onToggle: coord:onTreeNodeToggle,
			onSelect: coord:onTreeNodeSelect
		);
		bag:track(slot: 'procTree', emitter: coord:processTreeRoots(), collector: coord:processTreeRoots():collect(
			onEmit: local Function([TreeNode] is nextRoots){
				procTree:setRoots(roots: Array(nextRoots));
				procTree:invalidate();
			}
		));
		local Node is procTreePage: processPageWithBars(body: procTree as Node, toastSlotPrefix: 'treeToast');
		procTable: TableView(
			columns: Array(['PID', 'Name', 'User', 'Group', 'PPID', 'CPU', 'Memory']),
			expand: true,
			flexCol: 1,
			sortable: true,
			autoSort: true,
			onSelect: selectGridRow
		);
		applyGridRows(table: procTable, rows: coord:processGridRows():current());
		bag:track(slot: 'procGrid', emitter: coord:processGridRows(), collector: coord:processGridRows():collect(
			onEmit: local Function([ProcessGridRow] is nextRows){
				applyGridRows(table: procTable, rows: nextRows);
			}
		));
		local Node is procGridPage: processPageWithBars(body: procTable as Node, toastSlotPrefix: 'gridToast');
		local TabContainer is tabs: (
			titlesEmitter: coord:tabTitles(),
			selectedIndex: coord:selectedTab(),
			onTabChange: coord:onTabChange,
			pages: Array([
				procTreePage,
				procGridPage,
				Panel() as Node,
				Panel() as Node
			])
		);
		local Node is themeBtn: iconButton(
			svg: coord:themeIconSvg(),
			label: coord:themeLabel(),
			tooltip: 'Toggle Light / Dark theme',
			onClick: coord:toggleTheme
		);
		local Node is aboutBtn: iconButton(
			svg: coord:aboutIconSvg(),
			label: 'About',
			tooltip: 'About Spectate System Monitor',
			onClick: coord:openAbout
		);
		local Bar is statusBar: (
			leftWidgets: Array([
				ImageSvg(svg: coord:refreshIconSvg(), widthPt: 11.0, heightPt: 11.0, useTint: true) as Node,
				SelectDropdown(
					optionsEmitter: coord:refreshRateOptions(),
					selectedIndex: coord:refreshRateIndex(),
					compact: true,
					tooltip: 'Monitor refresh rate',
					onSelect: coord:onRefreshRateChange
				) as Node
			]),
			rightWidgets: Array([
				themeBtn,
				aboutBtn
			]),
			drawTopBorder: true,
			drawBottomBorder: false
		);
		return Column(
			flexFlags: Array([true, false]),
			children: Array([
				Padding(all: 6.0, child: tabs) as Node,
				statusBar as Node
			])
		);
	}

	## Returns the secondary dialogs managed by [AppView].
	replace Function of Array of ISuitDialog is dialogs(){ appDialogs }

	## Releases reactive view subscriptions when torn down.
	replace Function is onDestroy(){
		bag:clear();
		procTable:onSelect: local Function(Int is _idx){};
	}
}
