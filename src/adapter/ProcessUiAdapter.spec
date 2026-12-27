#! Package specLangSpectate:adapter
#! View-layer adapter bridging pure [IProcessCoordinator] models to `base:wardrobe` widgets.

## Adapts [ProcessTreeRow], [ProcessGridRow], and [NoticeKind] emitters to wardrobe DTOs and callbacks.
Class is ProcessUiAdapter{
	replace [String] is namespace: ['specLangSpectate', 'adapter'];

	merge [[String]] is using: [
		['base', 'signal', [EnumEmitter, ListEmitter, SignalBag]],
		['base', 'struct', Array],
		['base', 'wardrobe', [TableRow, ToastKind, TreeNode]],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessCoordinator],
		['specLangSpectate', 'model', [NoticeKind, ProcessGridRow, ProcessTreeRow]],
		['specLangSpectate', 'util', CpuLoadLevel]
	];

	local IProcessCoordinator is proc;
	local SignalBag is bag: ();

	## Mapped [TreeNode] roots for `base:wardrobe:TreeView`.
	ListEmitter of TreeNode is treeRoots: ();
	## Mapped [TableRow] entries for `base:wardrobe:TableView`.
	ListEmitter of TableRow is gridRows: ();
	## Mapped [ToastKind] severity for `base:wardrobe:Toast`.
	EnumEmitter of ToastKind is confirmKind: (initial: ToastKind:WARNING);

	local held Function of ToastKind is toToastKind(NoticeKind is kind){
		return match(on: kind, when: [
			NoticeKind:INFO:    { ToastKind:INFO },
			NoticeKind:WARNING: { ToastKind:WARNING },
			NoticeKind:ERROR:   { ToastKind:ERROR }
		]);
	}

	local held Function of Int is tintForLoadLevel(CpuLoadLevel is level){
		return match(on: level, when: [
			CpuLoadLevel:HIGH:     { -1 },
			CpuLoadLevel:MODERATE: { 3 },
			CpuLoadLevel:LOW:      { 2 },
			CpuLoadLevel:IDLE:     { 0 }
		]);
	}

	local held Function of TreeNode is toTreeNode(ProcessTreeRow is row){
		local Array of String is cols: Array();
		local [String] is srcCols: row:columns();
		times srcCols:length() { (Int is i)
			cols:add(item: srcCols:get(index: i, default: ''));
		}
		local Array of TreeNode is kids: Array();
		local [ProcessTreeRow] is srcKids: row:children();
		times srcKids:length() { (Int is j)
			kids:add(item: ProcessUiAdapter:toTreeNode(row: srcKids:get(index: j)));
		}
		return TreeNode(
			id: row:id(),
			label: row:label(),
			expandable: row:expandable(),
			expanded: row:expanded(),
			loaded: true,
			canActivate: row:canActivate(),
			badgeText: row:badgeText(),
			badgeClickable: row:badgeClickable(),
			children: kids,
			columns: cols
		);
	}

	local held Function of [TreeNode] is mapTreeRows([ProcessTreeRow] is rows){
		local [TreeNode] is out: [];
		times rows:length() { (Int is i)
			out:push(item: ProcessUiAdapter:toTreeNode(row: rows:get(index: i)));
		}
		return out;
	}

	local held Function of [TableRow] is mapGridRows([ProcessGridRow] is rows){
		local [TableRow] is out: [];
		times rows:length() { (Int is i)
			local ProcessGridRow is row: rows:get(index: i);
			local Array of String is cells: Array();
			local [String] is srcCells: row:cells();
			times srcCells:length() { (Int is c)
				cells:add(item: srcCells:get(index: c, default: ''));
			}
			local Array of Int is sortNums: Array();
			local Array of Boolean is hasSortNum: Array();
			local [Float] is srcSorts: row:sortValues();
			times srcSorts:length() { (Int is s)
				local Boolean is numeric: s == 0 || s == 4 || s == 5 || s == 6;
				sortNums:add(item: if({ numeric }, { srcSorts:get(index: s, default: 0.0) as Int }, { 0 }));
				hasSortNum:add(item: numeric);
			}
			out:push(item: TableRow(
				cells: cells,
				sortNums: sortNums,
				hasSortNum: hasSortNum,
				rowTintKind: ProcessUiAdapter:tintForLoadLevel(level: row:loadLevel()),
				rowKey: row:key(),
				canActivate: row:canActivate(),
				badgeText: row:badgeText(),
				badgeClickable: row:badgeClickable()
			));
		}
		return out;
	}

	## Initializes [ProcessUiAdapter] and subscribes to [proc]'s UI-agnostic emitters.
	replace Function is init(IProcessCoordinator is proc){
		:proc: proc;
		treeRoots: (initial: ProcessUiAdapter:mapTreeRows(rows: proc:processTreeRoots:current()));
		gridRows: (initial: ProcessUiAdapter:mapGridRows(rows: proc:processGridRows:current()));
		confirmKind: (initial: ProcessUiAdapter:toToastKind(kind: proc:confirmKind:current()));
		bag:track(slot: 'tree', emitter: proc:processTreeRoots, collector: proc:processTreeRoots:collect(
			onEmit: local Function([ProcessTreeRow] is rows){
				treeRoots:emit(value: ProcessUiAdapter:mapTreeRows(rows: rows));
			}
		));
		bag:track(slot: 'grid', emitter: proc:processGridRows, collector: proc:processGridRows:collect(
			onEmit: local Function([ProcessGridRow] is rows){
				gridRows:emit(value: ProcessUiAdapter:mapGridRows(rows: rows));
			}
		));
		bag:track(slot: 'kind', emitter: proc:confirmKind, collector: proc:confirmKind:collect(
			onEmit: local Function(NoticeKind is kind){
				confirmKind:emit(value: ProcessUiAdapter:toToastKind(kind: kind));
			}
		));
	}

	## Forwards a [TreeNode] expand/collapse toggle to [IProcessCoordinator].
	Function is onTreeToggle(TreeNode is node){
		proc:onTreeNodeToggle(id: node:id, expanded: node:expanded);
	}

	## Forwards a [TreeNode] selection to [IProcessCoordinator].
	Function is onTreeSelect(TreeNode is node){
		proc:onTreeNodeSelect(id: node:id);
	}

	## Forwards a [TreeNode] activation / leaf click to [IProcessCoordinator].
	Function is onTreeOpen(TreeNode is node){
		proc:onTreeNodeOpen(id: node:id);
	}

	## Forwards a [TreeNode] descendant badge click to [IProcessCoordinator].
	Function is onTreeBadgeClick(TreeNode is node){
		proc:onTreeBadgeClick(id: node:id);
	}

	## Releases all signal subscriptions owned by this adapter.
	Function is dispose(){
		bag:clear();
	}
}
