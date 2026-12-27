#! Package specLangSpectate:coordinator
#! UI-agnostic coordinator managing process snapshots, deltas, filtering, search, and actions.

## Implementation of [IProcessCoordinator].
Class of IProcessCoordinator is ProcessCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, EnumEmitter, IntEmitter, ListEmitter, StringListEmitter, TextEmitter]],
		['base', 'struct', [Array, Map]],
		['base', 'sys', [ProcessAction, ProcessInfo]],
		['specLangSpectate', 'coordinator', [ProcessActionCapabilities]],
		['specLangSpectate', 'coordinator', 'interfaces', [IClock, IIconProvider, IProcessCoordinator, IProcessNavigator, IProcessProvider]],
		['specLangSpectate', 'model', [NoticeKind, ProcessGridRow, ProcessSnapshot, ProcessTreeRow]],
		['specLangSpectate', 'util', [CpuLoadLevel, FormatUtil, MetricMath, MonitorLabels, ProcessActionMeta, ProcessFilter, ProcessMatcher, ProcessTreeBuilder]]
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
	local IProcessNavigator is navigator;
	local ProcessActionCapabilities is caps;
	replace ListEmitter of ProcessTreeRow is processTreeRoots: ();
	replace ListEmitter of ProcessGridRow is processGridRows: ();
	replace TextEmitter is processSummary: (initial: '');
	replace StringListEmitter is processFilterOptions: (initial: filterLabels);
	replace IntEmitter is processFilterIndex: (initial: defaultFilterIndex);
	replace TextEmitter is searchQuery: (initial: '');
	replace IntEmitter is selectedPid: (initial: -1);
	replace BoolEmitter is confirmVisible: (initial: false);
	replace TextEmitter is confirmTitle: (initial: '');
	replace TextEmitter is confirmMessage: (initial: '');
	replace EnumEmitter of NoticeKind is confirmKind: (initial: NoticeKind:WARNING);
	replace TextEmitter is confirmActionLabel: (initial: MonitorLabels:CONFIRM);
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

	## Initializes [ProcessCoordinator] with [processProvider], [clock], [icons], and [navigator].
	replace Function is init(
		IProcessProvider is processProvider,
		IClock is clock,
		IIconProvider is icons,
		IProcessNavigator is navigator
	){
		:processProvider: processProvider;
		:navigator: navigator;
		caps: (provider: processProvider, icons: icons);
		selfPid: processProvider:selfPid();
		currentUser: processProvider:currentUser();
		local Int is detectedCores: processProvider:threadCount();
		coreCount: if({ detectedCores > 0 }, { detectedCores }, { 1 });
		applySnapshot(snap: ProcessCoordinator:sampleSnapshot(provider: processProvider, clock: clock));
	}

	## Samples all running processes and their CPU/memory metrics via [provider] and [clock].
	held Function of ProcessSnapshot is sampleSnapshot(IProcessProvider is provider, IClock is clock){
		local Int is nowMs: clock:monotonicMs();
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

	## Updates the Process Tree, Process Grid, and summary emitters from [snap].
	Function is applySnapshot(ProcessSnapshot is snap){
		local Array of ProcessInfo is procs: snap:procs();
		if { collapsedIds:length() > 0 } then {
			local Map[String, Boolean] is alive: Map();
			procs:each(action: local Function(ProcessInfo is p){
				alive:set(key: p:pid as String, value: true);
			});
			local Map[String, Boolean] is pruned: Map();
			collapsedIds:keys():each(action: local Function(String is id){
				if { alive:has(key: id) } then { pruned:set(key: id, value: true); }
			});
			collapsedIds: pruned;
		}
		local Int is elapsedMs: MetricMath:elapsedMs(prevMs: prevSampleMs, nowMs: snap:sampledAtMs());
		local Map[String, Int] is nextCpuByPid: Map();
		local Map[String, Int] is cpuTenthsByPid: Map();
		local Array of Int is cpuUsArr: snap:cpuUs();
		times procs:length() { (Int is i)
			local ProcessInfo is p: procs:get(index: i);
			local String is pidKey: p:pid as String;
			local Int is curCpuUs: cpuUsArr:get(index: i, default: 0);
			nextCpuByPid:set(key: pidKey, value: curCpuUs);
			local Int is cpuTenths: 0;
			if { elapsedMs > 0 && prevCpuUsByPid:has(key: pidKey) } then {
				cpuTenths: MetricMath:cpuPctTenths(
					deltaCpuUs: curCpuUs - prevCpuUsByPid:get(key: pidKey, default: curCpuUs),
					elapsedMs: elapsedMs,
					coreCount: coreCount
				);
			}
			cpuTenthsByPid:set(key: pidKey, value: cpuTenths);
		}
		prevCpuUsByPid: nextCpuByPid;
		prevSampleMs: snap:sampledAtMs();
		lastCpuTenthsByPid: cpuTenthsByPid;
		lastSnap: snap;
		local Int is sel: selectedPid:current();
		if { sel > 0 } then {
			local Boolean is stillAlive: false;
			times procs:length() { (Int is i)
				if { procs:get(index: i):pid == sel } then { stillAlive: true; }
			}
			if { !stillAlive } then {
				selectedPid:emit(value: -1);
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
		local ProcessFilter is activeFilter: filters:get(index: processFilterIndex:current(), default: ProcessFilter:SYSTEM_PROCESSES);
		local Boolean is showAll: activeFilter == ProcessFilter:SYSTEM_PROCESSES || currentUser:length() == 0;
		local String is query: searchQuery:current();
		local Array of ProcessInfo is procs: lastSnap:procs();
		local Array of Int is mems: lastSnap:memKb();
		local Array of Boolean is canInsp: lastSnap:inspectable();
		local Array of ProcessInfo is filteredProcs: Array();
		local Array of Int is filteredMemKb: Array();
		local Map[String, Boolean] is inspectMap: Map();
		local Map[Int, ProcessInfo] is byPid: Map();
		local Map[Int, Array of Int] is childrenByPpid: Map();
		local Array of Int is allPids: Array();
		local Int is scopeCount: 0;
		local Int is totalCpuTenths: 0;
		local Int is totalMemKb: 0;
		times procs:length() { (Int is i)
			local ProcessInfo is p: procs:get(index: i);
			if { showAll || p:user == currentUser } then {
				local String is pidKey: p:pid as String;
				local Int is curMemKb: mems:get(index: i, default: 0);
				local Int is cpuTenths: lastCpuTenthsByPid:get(key: pidKey, default: 0);
				local Boolean is canOpen: canInsp:get(index: i, default: false);
				scopeCount: scopeCount + 1;
				totalCpuTenths: totalCpuTenths + cpuTenths;
				totalMemKb: totalMemKb + curMemKb;
				if { ProcessMatcher:matches(proc: p, query: query) } then {
					filteredProcs:add(item: p);
					filteredMemKb:add(item: curMemKb);
					inspectMap:set(key: pidKey, value: canOpen);
					byPid:set(key: p:pid, value: p);
					allPids:add(item: p:pid);
				}
			}
		}
		times filteredProcs:length() { (Int is i)
			local ProcessInfo is p: filteredProcs:get(index: i);
			if { p:ppid > 0 && p:ppid != p:pid && byPid:has(key: p:ppid) } then {
				if { !childrenByPpid:has(key: p:ppid) } then {
					childrenByPpid:set(key: p:ppid, value: Array());
				}
				childrenByPpid:get(key: p:ppid, default: Array()):add(item: p:pid);
			}
		}
		local [ProcessTreeRow] is roots: ProcessTreeBuilder:build(procs: filteredProcs, collapsedIds: collapsedIds, inspectableByPid: inspectMap);
		local Map[Int, Int] is descByPid: ProcessTreeBuilder:descendantCounts(childrenByPpid: childrenByPpid, allPids: allPids);
		local [ProcessGridRow] is gridRows: [];
		times filteredProcs:length() { (Int is i)
			local ProcessInfo is p: filteredProcs:get(index: i);
			local String is pidKey: p:pid as String;
			local Int is curMemKb: filteredMemKb:get(index: i, default: 0);
			local Int is cpuTenths: lastCpuTenthsByPid:get(key: pidKey, default: 0);
			local Boolean is canOpen: inspectMap:get(key: pidKey, default: false);
			local Int is desc: descByPid:get(key: p:pid, default: 0);
			local String is cpuStr: "{{FormatUtil:formatTenths(tenths: cpuTenths)}}%";
			local String is memStr: FormatUtil:formatMemoryKb(kb: curMemKb);
			gridRows:push(item: ProcessGridRow(
				key: pidKey,
				cells: [pidKey, p:name, p:user, p:group, p:ppid as String, cpuStr, memStr],
				sortValues: [p:pid as Float, 0.0, 0.0, 0.0, p:ppid as Float, cpuTenths as Float, curMemKb as Float],
				loadLevel: cpuLoadLevel(cpuTenths: cpuTenths),
				canActivate: canOpen,
				badgeText: if({ desc > 0 }, { "{{desc}}" }, { '' }),
				badgeClickable: desc > 0 && canOpen
			));
		}
		processTreeRoots:emit(value: roots);
		if { totalCpuTenths > 1000 } then { totalCpuTenths: 1000; }
		processGridRows:emit(value: gridRows);
		processSummary:emit(value: "{{scopeCount}} · {{FormatUtil:formatTenths(tenths: totalCpuTenths)}}% {{MonitorLabels:CPU}} · {{FormatUtil:formatGbFromKb(kb: totalMemKb)}}");
	}

	local Function of String is processNameForPid(Int is pid){
		local Array of ProcessInfo is procs: lastSnap:procs();
		times procs:length() { (Int is i)
			local ProcessInfo is p: procs:get(index: i);
			if { p:pid == pid } then { return p:name; }
		}
		return '';
	}

	replace Function of Boolean is canPause(){ caps:canPause() }
	replace Function of Boolean is canResume(){ caps:canResume() }
	replace Function of Boolean is canInterrupt(){ caps:canInterrupt() }
	replace Function of Boolean is canReload(){ caps:canReload() }
	replace Function of Boolean is canTerminate(){ caps:canTerminate() }
	replace Function of Boolean is canKill(){ caps:canKill() }
	replace Function of String is pauseIcon(){ caps:pauseIcon() }
	replace Function of String is resumeIcon(){ caps:resumeIcon() }
	replace Function of String is interruptIcon(){ caps:interruptIcon() }
	replace Function of String is reloadIcon(){ caps:reloadIcon() }
	replace Function of String is terminateIcon(){ caps:terminateIcon() }
	replace Function of String is killIcon(){ caps:killIcon() }

	replace Function is onProcessFilterChange(Int is idx){
		if { idx < 0 || idx >= filterLabels:length() } then { return; }
		processFilterIndex:emit(value: idx);
		emitFiltered();
	}

	replace Function is onSearchQueryChange(String is query){
		if { searchQuery:current() == query } then { return; }
		searchQuery:emit(value: query);
		emitFiltered();
	}

	replace Function is onTreeNodeToggle(String is id, Boolean is expanded){
		if { expanded } then { collapsedIds:remove(key: id); }
		else { collapsedIds:set(key: id, value: true); }
	}

	replace Function is onTreeNodeSelect(String is id){
		selectedPid:emit(value: FormatUtil:parsePid(raw: id));
	}

	local Function is openMiniForPid(Int is pid, Boolean is asGroup: false){
		if { pid <= 0 || !processProvider:canInspectPid(pid: pid) } then { return; }
		local String is name: '';
		local String is user: '';
		local String is group: '';
		local Int is ppid: 0;
		local Array of ProcessInfo is procs: lastSnap:procs();
		times procs:length() { (Int is i)
			local ProcessInfo is p: procs:get(index: i);
			if { p:pid == pid } then {
				name: p:name;
				user: p:user;
				group: p:group;
				ppid: p:ppid;
			}
		}
		if { asGroup } then {
			navigator:openGroupMiniMonitor(pid: pid, name: name, user: user, group: group, ppid: ppid);
		} else {
			navigator:openMiniMonitor(pid: pid, name: name, user: user, group: group, ppid: ppid);
		}
	}

	replace Function is onTreeNodeOpen(String is id){ openMiniForPid(pid: FormatUtil:parsePid(raw: id)); }
	replace Function is onTreeBadgeClick(String is id){ openMiniForPid(pid: FormatUtil:parsePid(raw: id), asGroup: true); }
	replace Function is onGridKeySelect(String is key){ selectedPid:emit(value: FormatUtil:parsePid(raw: key)); }
	replace Function is onGridKeyOpen(String is key){ openMiniForPid(pid: FormatUtil:parsePid(raw: key)); }
	replace Function is onGridKeyBadgeClick(String is key){ openMiniForPid(pid: FormatUtil:parsePid(raw: key), asGroup: true); }

	local Function is requestAction(ProcessAction is action){
		local Int is pid: selectedPid:current();
		if { pid <= 0 || !processProvider:supportsAction(action: action) } then { return; }
		local String is label: ProcessActionMeta:label(action: action);
		local String is name: processNameForPid(pid: pid);
		local String is target: if({ name:length() > 0 }, { "{{name}} (PID {{pid}})" }, { "PID {{pid}}" });
		pendingAction: action;
		pendingPid: pid;
		confirmActionLabel:emit(value: label);
		if { pid == selfPid } then {
			confirmKind:emit(value: NoticeKind:ERROR);
			confirmTitle:emit(value: "{{label}} Spectate?");
			confirmMessage:emit(value: "{{target}} is Spectate itself — this may freeze or close the monitor.");
		} else {
			confirmKind:emit(value: if({ action == ProcessAction:KILL }, { NoticeKind:ERROR }, { NoticeKind:WARNING }));
			confirmTitle:emit(value: "{{label}} process?");
			confirmMessage:emit(value: "Send {{label}} to {{target}}?");
		}
		confirmVisible:emit(value: true);
	}

	replace Function is pauseSelected(){ requestAction(action: ProcessAction:PAUSE); }
	replace Function is resumeSelected(){ requestAction(action: ProcessAction:RESUME); }
	replace Function is interruptSelected(){ requestAction(action: ProcessAction:INTERRUPT); }
	replace Function is reloadSelected(){ requestAction(action: ProcessAction:HANGUP); }
	replace Function is terminateSelected(){ requestAction(action: ProcessAction:TERMINATE); }
	replace Function is killSelected(){ requestAction(action: ProcessAction:KILL); }

	replace Function is confirmPendingAction(){
		local Int is pid: pendingPid;
		local ProcessAction is act: pendingAction;
		cancelPendingAction();
		if { pid > 0 } then { processProvider:sendAction(pid: pid, action: act); }
	}

	replace Function is cancelPendingAction(){
		pendingPid: -1;
		confirmVisible:emit(value: false);
	}
}
