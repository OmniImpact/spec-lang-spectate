#! Package specLangSpectate:coordinator
#! Coordinator managing process snapshots, CPU/RAM deltas, filtering, search, and actions.

## Implementation of [IProcessCoordinator].
Class of IProcessCoordinator is ProcessCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, EnumEmitter, IntEmitter, ListEmitter, StringListEmitter, TextEmitter]],
		['base', 'struct', [Array, Map]],
		['base', 'sys', [ProcessAction, ProcessInfo, as Time()]],
		['base', 'wardrobe', [TableRow, ToastKind, TreeNode]],
		['specLangSpectate', 'coordinator', 'interfaces', [IProcessCoordinator, IProcessProvider]],
		['specLangSpectate', 'model', ProcessSnapshot],
		['specLangSpectate', 'util', [CpuLoadLevel, FormatUtil, MonitorIcons, MonitorLabels, ProcessActionMeta, ProcessFilter, ProcessMatcher, ProcessTreeBuilder]]
	];

	local [ProcessFilter] is filters: [
		ProcessFilter:USER_PROCESSES,
		ProcessFilter:SYSTEM_PROCESSES
	];
	local [String] is filterLabels: [
		ProcessFilter:USER_PROCESSES:value(),
		ProcessFilter:SYSTEM_PROCESSES:value()
	];
	local Int is defaultFilterIndex: ProcessCoordinator:indexForFilter(target: ProcessFilter:SYSTEM_PROCESSES);
	local IProcessProvider is processProvider;
	local ListEmitter of TreeNode is procTreeRootsEm: ();
	local ListEmitter of TableRow is procGridRowsEm: ();
	local TextEmitter is processSummaryEm: (initial: '');
	local StringListEmitter is processFilterOptionsEm: (initial: filterLabels);
	local IntEmitter is processFilterIndexEm: (initial: defaultFilterIndex);
	local TextEmitter is searchQueryEm: (initial: '');
	local IntEmitter is selectedPidEm: (initial: -1);
	local BoolEmitter is confirmVisibleEm: (initial: false);
	local TextEmitter is confirmTitleEm: (initial: '');
	local TextEmitter is confirmMessageEm: (initial: '');
	local EnumEmitter of ToastKind is confirmKindEm: (initial: ToastKind:WARNING);
	local TextEmitter is confirmActionLabelEm: (initial: MonitorLabels:CONFIRM);
	local Map[String, Boolean] is collapsedIds: Map();
	local Map[String, Int] is prevCpuUsByPid: Map();
	local Map[String, Int] is lastCpuTenthsByPid: Map();
	local ProcessSnapshot is lastSnap: ();
	local Int is prevSampleMs: 0;
	local Int is coreCount: 1;
	local Int is selfPid: 0;
	local String is currentUser: '';
	local ProcessAction is pendingAction: ProcessAction:TERMINATE;
	local Int is pendingPid: -1;
	local [ProcessAction] is cachedSupportedActions: [];
	local Function(Int, String, String, String, Int) is onOpenMiniMonitor: local Function(Int is _p, String is _n, String is _u, String is _g, Int is _pp){};

	## Initializes [ProcessCoordinator] with [processProvider] and populates initial process views.
	##
	## @param processProvider: Outbound process enumeration and signaling port.
	## @param onOpenMiniMonitor: Optional callback invoked when a process row is opened for mini-monitoring.
	replace Function is init(
		IProcessProvider is processProvider,
		Function(Int, String, String, String, Int) is onOpenMiniMonitor: local Function(Int is _p, String is _n, String is _u, String is _g, Int is _pp){}
	){
		:processProvider: processProvider;
		:onOpenMiniMonitor: onOpenMiniMonitor;
		selfPid: processProvider:selfPid();
		currentUser: processProvider:currentUser();
		local Int is detectedCores: processProvider:threadCount();
		coreCount: if({ detectedCores > 0 }, { detectedCores }, { 1 });
		local [ProcessAction] is order: ProcessActionMeta:ordered();
		times order:length() { (Int is i)
			local ProcessAction is a: order:get(index: i, default: ProcessAction:KILL);
			if { processProvider:supportsAction(action: a) } then {
				cachedSupportedActions:push(item: a);
			}
		}
		applySnapshot(snap: ProcessCoordinator:sampleSnapshot(provider: processProvider));
	}

	## Samples all running processes and their CPU/memory metrics via [provider].
	##
	## @param provider: Outbound process telemetry port.
	## @return: Thread-safe [ProcessSnapshot] with monotonic timestamp.
	held Function of ProcessSnapshot is sampleSnapshot(IProcessProvider is provider){
		local Int is nowMs: Time:monotonicMs();
		local Array of ProcessInfo is procs: provider:listProcesses();
		local Array of Int is cpus: Array();
		local Array of Int is mems: Array();
		local Array of Boolean is canInsp: Array();
		procs:each(action: local Function(ProcessInfo is p){
			cpus:add(item: provider:pidCpuTimeUs(pid: p:pid));
			mems:add(item: provider:pidMemoryKb(pid: p:pid));
			canInsp:add(item: provider:canInspectPid(pid: p:pid));
		});
		return ProcessSnapshot(procs: procs, cpuUs: cpus, memKb: mems, inspectable: canInsp, sampledAtMs: nowMs);
	}

	local Function of CpuLoadLevel is cpuLoadLevel(Int is cpuTenths){
		if { cpuTenths >= 200 } then { return CpuLoadLevel:HIGH; }
		if { cpuTenths >= 20 } then { return CpuLoadLevel:MODERATE; }
		if { cpuTenths >= 1 } then { return CpuLoadLevel:LOW; }
		return CpuLoadLevel:IDLE;
	}

	local Function of Int is rowTintForLoad(CpuLoadLevel is level){
		return match(on: level, when: [
			CpuLoadLevel:HIGH:     { -1 },
			CpuLoadLevel:MODERATE: { 3 },
			CpuLoadLevel:LOW:      { 2 },
			CpuLoadLevel:IDLE:     { 0 }
		]);
	}

	## Updates the Process Tree, Process Grid, and summary emitters from [snap].
	##
	## @param snap: Latest running process snapshot and per-PID counters.
	Function is applySnapshot(ProcessSnapshot is snap){
		if { collapsedIds:length() > 0 } then {
			local Map[String, Boolean] is alive: Map();
			snap:procs:each(action: local Function(ProcessInfo is p){
				alive:set(key: p:pid as String, value: true);
			});
			local Map[String, Boolean] is pruned: Map();
			collapsedIds:keys():each(action: local Function(String is id){
				if { alive:has(key: id) } then { pruned:set(key: id, value: true); }
			});
			collapsedIds: pruned;
		}
		local Int is elapsedMs: if({ prevSampleMs > 0 && snap:sampledAtMs > prevSampleMs }, { snap:sampledAtMs - prevSampleMs }, { 0 });
		local Int is denom: elapsedMs * coreCount;
		local Map[String, Int] is nextCpuByPid: Map();
		local Map[String, Int] is cpuTenthsByPid: Map();
		times snap:procs:length() { (Int is i)
			local ProcessInfo is p: snap:procs:get(index: i);
			local String is pidKey: p:pid as String;
			local Int is curCpuUs: snap:cpuUs:get(index: i, default: 0);
			nextCpuByPid:set(key: pidKey, value: curCpuUs);
			local Int is cpuTenths: 0;
			if { denom > 0 && prevCpuUsByPid:has(key: pidKey) } then {
				local Int is dCpu: curCpuUs - prevCpuUsByPid:get(key: pidKey, default: curCpuUs);
				if { dCpu > 0 } then { cpuTenths: dCpu / denom; }
			}
			cpuTenthsByPid:set(key: pidKey, value: cpuTenths);
		}
		prevCpuUsByPid: nextCpuByPid;
		prevSampleMs: snap:sampledAtMs;
		lastCpuTenthsByPid: cpuTenthsByPid;
		lastSnap: snap;
		local Int is sel: selectedPidEm:current();
		if { sel > 0 } then {
			local Boolean is stillAlive: false;
			times snap:procs:length() { (Int is i)
				if { snap:procs:get(index: i):pid == sel } then { stillAlive: true; }
			}
			if { !stillAlive } then {
				selectedPidEm:emit(value: -1);
				if { pendingPid == sel } then { cancelPendingAction(); }
			}
		}
		emitFiltered();
	}

	local held Function of Int is indexForFilter(ProcessFilter is target){
		return match(on: target, when: [
			ProcessFilter:USER_PROCESSES:   { 0 },
			ProcessFilter:SYSTEM_PROCESSES: { 1 }
		]);
	}

	local Function is emitFiltered(){
		local ProcessFilter is activeFilter: filters:get(index: processFilterIndexEm:current(), default: ProcessFilter:SYSTEM_PROCESSES);
		local Boolean is showAll: activeFilter == ProcessFilter:SYSTEM_PROCESSES || currentUser:length() == 0;
		local String is query: searchQueryEm:current();
		local Array of ProcessInfo is filteredProcs: Array();
		local Int is scopeCount: 0;
		local Int is totalCpuTenths: 0;
		local Int is totalMemKb: 0;
		local [TableRow] is gridRows: [];
		local Map[String, Boolean] is inspectMap: Map();
		times lastSnap:procs:length() { (Int is i)
			local ProcessInfo is p: lastSnap:procs:get(index: i);
			local Boolean is scopeOk: showAll || p:user == currentUser;
			if { scopeOk } then {
				local String is pidKey: p:pid as String;
				local Int is curMemKb: lastSnap:memKb:get(index: i, default: 0);
				local Int is cpuTenths: lastCpuTenthsByPid:get(key: pidKey, default: 0);
				local Boolean is canOpen: lastSnap:inspectable:get(index: i, default: false);
				scopeCount: scopeCount + 1;
				totalCpuTenths: totalCpuTenths + cpuTenths;
				totalMemKb: totalMemKb + curMemKb;
				if { ProcessMatcher:matches(proc: p, query: query) } then {
					filteredProcs:add(item: p);
					inspectMap:set(key: pidKey, value: canOpen);
					local String is cpuStr: "{{FormatUtil:formatTenths(tenths: cpuTenths)}}%";
					local String is memStr: FormatUtil:formatMemoryKb(kb: curMemKb);
					gridRows:push(item: TableRow(
						cells: Array([pidKey, p:name, p:user, p:group, p:ppid as String, cpuStr, memStr]),
						sortNums: Array([p:pid, 0, 0, 0, p:ppid, cpuTenths, curMemKb]),
						hasSortNum: Array([true, false, false, false, true, true, true]),
						rowTintKind: rowTintForLoad(level: cpuLoadLevel(cpuTenths: cpuTenths)),
						rowKey: pidKey,
						canActivate: canOpen
					));
				}
			}
		}
		local Array of TreeNode is roots: ProcessTreeBuilder:build(procs: filteredProcs, collapsedIds: collapsedIds, inspectableByPid: inspectMap);
		local [TreeNode] is rootList: [];
		roots:each(action: local Function(TreeNode is n){
			rootList:push(item: n);
		});
		procTreeRootsEm:emit(value: rootList);
		if { totalCpuTenths > 1000 } then { totalCpuTenths: 1000; }
		procGridRowsEm:emit(value: gridRows);
		local String is cpuSum: FormatUtil:formatTenths(tenths: totalCpuTenths);
		local String is memSum: FormatUtil:formatGbFromKb(kb: totalMemKb);
		processSummaryEm:emit(value: "{{scopeCount}} · {{cpuSum}}% {{MonitorLabels:CPU}} · {{memSum}}");
	}

	local Function of String is processNameForPid(Int is pid){
		times lastSnap:procs:length() { (Int is i)
			local ProcessInfo is p: lastSnap:procs:get(index: i);
			if { p:pid == pid } then { return p:name; }
		}
		return '';
	}

	replace Function of ListEmitter of TreeNode is processTreeRoots(){ procTreeRootsEm }
	replace Function of ListEmitter of TableRow is processGridRows(){ procGridRowsEm }
	replace Function of TextEmitter is processSummary(){ processSummaryEm }
	replace Function of StringListEmitter is processFilterOptions(){ processFilterOptionsEm }
	replace Function of IntEmitter is processFilterIndex(){ processFilterIndexEm }
	replace Function of TextEmitter is searchQuery(){ searchQueryEm }
	replace Function of [ProcessAction] is supportedActions(){ cachedSupportedActions }
	replace Function of Boolean is canPause(){ processProvider:supportsAction(action: ProcessAction:PAUSE) }
	replace Function of Boolean is canResume(){ processProvider:supportsAction(action: ProcessAction:RESUME) }
	replace Function of Boolean is canInterrupt(){ processProvider:supportsAction(action: ProcessAction:INTERRUPT) }
	replace Function of Boolean is canReload(){ processProvider:supportsAction(action: ProcessAction:HANGUP) }
	replace Function of Boolean is canTerminate(){ processProvider:supportsAction(action: ProcessAction:TERMINATE) }
	replace Function of Boolean is canKill(){ processProvider:supportsAction(action: ProcessAction:KILL) }
	replace Function of String is pauseIcon(){ MonitorIcons:forProcessAction(action: ProcessAction:PAUSE) }
	replace Function of String is resumeIcon(){ MonitorIcons:forProcessAction(action: ProcessAction:RESUME) }
	replace Function of String is interruptIcon(){ MonitorIcons:forProcessAction(action: ProcessAction:INTERRUPT) }
	replace Function of String is reloadIcon(){ MonitorIcons:forProcessAction(action: ProcessAction:HANGUP) }
	replace Function of String is terminateIcon(){ MonitorIcons:forProcessAction(action: ProcessAction:TERMINATE) }
	replace Function of String is killIcon(){ MonitorIcons:forProcessAction(action: ProcessAction:KILL) }
	replace Function of BoolEmitter is confirmVisible(){ confirmVisibleEm }
	replace Function of TextEmitter is confirmTitle(){ confirmTitleEm }
	replace Function of TextEmitter is confirmMessage(){ confirmMessageEm }
	replace Function of EnumEmitter of ToastKind is confirmKind(){ confirmKindEm }
	replace Function of TextEmitter is confirmActionLabel(){ confirmActionLabelEm }
	replace Function of IntEmitter is selectedPid(){ selectedPidEm }

	replace Function is onProcessFilterChange(Int is idx){
		if { idx < 0 || idx >= filterLabels:length() } then { return; }
		processFilterIndexEm:emit(value: idx);
		emitFiltered();
	}

	replace Function is onSearchQueryChange(String is query){
		if { searchQueryEm:current() == query } then { return; }
		searchQueryEm:emit(value: query);
		emitFiltered();
	}

	replace Function is onTreeNodeToggle(TreeNode is node){
		if { node:expanded } then {
			collapsedIds:remove(key: node:id);
		} else {
			collapsedIds:set(key: node:id, value: true);
		}
	}

	replace Function is onTreeNodeSelect(TreeNode is node){
		selectedPidEm:emit(value: FormatUtil:parsePid(raw: node:id));
	}

	local Function is openMiniForPid(Int is pid, String is fallbackName: ''){
		if { pid <= 0 } then { return; }
		local String is name: fallbackName;
		local String is user: '';
		local String is group: '';
		local Int is ppid: 0;
		times lastSnap:procs:length() { (Int is i)
			local ProcessInfo is p: lastSnap:procs:get(index: i);
			if { p:pid == pid } then {
				name: p:name;
				user: p:user;
				group: p:group;
				ppid: p:ppid;
			}
		}
		local Function(Int, String, String, String, Int) is cb: onOpenMiniMonitor;
		cb(pid, name, user, group, ppid);
	}

	replace Function is onTreeNodeOpen(TreeNode is node){
		if { !node:canActivate } then { return; }
		openMiniForPid(pid: FormatUtil:parsePid(raw: node:id), fallbackName: node:label);
	}

	replace Function is onGridKeyOpen(String is key){
		openMiniForPid(pid: FormatUtil:parsePid(raw: key));
	}

	replace Function is onGridKeySelect(String is key){
		selectedPidEm:emit(value: FormatUtil:parsePid(raw: key));
	}

	replace Function is onProcessAction(ProcessAction is action){
		local Int is pid: selectedPidEm:current();
		if { pid <= 0 || !processProvider:supportsAction(action: action) } then { return; }
		local String is label: ProcessActionMeta:label(action: action);
		local String is name: processNameForPid(pid: pid);
		local String is target: if({ name:length() > 0 }, { "{{name}} (PID {{pid}})" }, { "PID {{pid}}" });
		local Boolean is isSelf: pid == selfPid;
		pendingAction: action;
		pendingPid: pid;
		confirmActionLabelEm:emit(value: label);
		if { isSelf } then {
			confirmKindEm:emit(value: ToastKind:ERROR);
			confirmTitleEm:emit(value: "{{label}} Spectate?");
			confirmMessageEm:emit(value: "{{target}} is Spectate itself — this may freeze or close the monitor.");
		} else {
			confirmKindEm:emit(value: if({ action == ProcessAction:KILL }, { ToastKind:ERROR }, { ToastKind:WARNING }));
			confirmTitleEm:emit(value: "{{label}} process?");
			confirmMessageEm:emit(value: "Send {{label}} to {{target}}?");
		}
		confirmVisibleEm:emit(value: true);
	}

	replace Function is pauseSelected(){ onProcessAction(action: ProcessAction:PAUSE); }
	replace Function is resumeSelected(){ onProcessAction(action: ProcessAction:RESUME); }
	replace Function is interruptSelected(){ onProcessAction(action: ProcessAction:INTERRUPT); }
	replace Function is reloadSelected(){ onProcessAction(action: ProcessAction:HANGUP); }
	replace Function is terminateSelected(){ onProcessAction(action: ProcessAction:TERMINATE); }
	replace Function is killSelected(){ onProcessAction(action: ProcessAction:KILL); }

	replace Function is confirmPendingAction(){
		local Int is pid: pendingPid;
		local ProcessAction is act: pendingAction;
		cancelPendingAction();
		if { pid > 0 } then {
			processProvider:sendAction(pid: pid, action: act);
		}
	}

	replace Function is cancelPendingAction(){
		pendingPid: -1;
		confirmVisibleEm:emit(value: false);
	}
}
