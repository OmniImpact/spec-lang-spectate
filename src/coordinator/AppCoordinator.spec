#! Package specLangSpectate:coordinator
#! Coordinator managing state for spec-lang-spectate.

## Implementation of [IAppCoordinator].
Class of IAppCoordinator is AppCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['base', 'signal', [BoolEmitter, EnumEmitter, IntEmitter, ListEmitter, StringListEmitter, TextEmitter]],
		['base', 'struct', [Array, Map]],
		['base', 'sys', [Process, ProcessAction, ProcessInfo, as Time()]],
		['base', 'wardrobe', [ToastKind, TreeNode]],
		['specLangSpectate', 'model', [ProcessGridRow, ProcessSnapshot]],
		['specLangSpectate', 'coordinator', 'interfaces', [IAppCoordinator, IProcessProvider, ISettingsStore]],
		['specLangSpectate', 'util', [MonitorTab, ProcessFilter, ProcessMatcher, ProcessTreeBuilder, RefreshRate]]
	];

	local [String] is titles: [
		MonitorTab:PROCESS_TREE:value(),
		MonitorTab:PROCESS_GRID:value(),
		MonitorTab:ACTIVITY_MONITOR:value(),
		MonitorTab:DISC_STATUS:value()
	];
	local [String] is rateLabels: ['0.5s', '1s', '2s', '5s', '10s'];
	local [Int] is rateValuesMs: [
		RefreshRate:FAST_500:value(),
		RefreshRate:NORMAL_1S:value(),
		RefreshRate:SLOW_2S:value(),
		RefreshRate:SLOW_5S:value(),
		RefreshRate:SLOW_10S:value()
	];
	local [String] is filterLabels: [
		ProcessFilter:USER_PROCESSES:value(),
		ProcessFilter:SYSTEM_PROCESSES:value()
	];
	local ISettingsStore is store;
	local IProcessProvider is processProvider;
	local ListEmitter of TreeNode is procTreeRootsEm: ();
	local ListEmitter of ProcessGridRow is procGridRowsEm: ();
	local TextEmitter is processSummaryEm: (initial: '');
	local StringListEmitter is processFilterOptionsEm: (initial: filterLabels);
	local IntEmitter is processFilterIndexEm: (initial: 1);
	local TextEmitter is searchQueryEm: (initial: '');
	local Map[String, Boolean] is collapsedIds: Map();
	local Map[String, Int] is prevCpuUsByPid: Map();
	local Map[String, Int] is lastCpuTenthsByPid: Map();
	local ProcessSnapshot is lastSnap: ();
	local Int is prevSampleMs: 0;
	local Int is coreCount: 1;
	local String is currentUser: '';
	local Function(Int) is onRefreshMsChanged: local Function(Int is _ms){};
	local String is sunIconSvg: '';
	local String is moonIconSvg: '';
	local IntEmitter is selectedPidEm: (initial: -1);
	local BoolEmitter is confirmVisibleEm: (initial: false);
	local TextEmitter is confirmTitleEm: (initial: '');
	local TextEmitter is confirmMessageEm: (initial: '');
	local EnumEmitter of ToastKind is confirmKindEm: (initial: ToastKind:WARNING);
	local TextEmitter is confirmActionLabelEm: (initial: 'Confirm');
	local ProcessAction is pendingAction: ProcessAction:TERMINATE;
	local Int is pendingPid: -1;
	local Int is selfPid: 0;
	local Map[String, String] is actionIcons: Map();
	local [ProcessAction] is cachedSupportedActions: [];
	local TextEmitter is refreshIconEm: (initial: '');
	local StringListEmitter is tabTitlesEm: (initial: titles);
	local IntEmitter is selectedTabEm: (initial: 0);
	local TextEmitter is statusEm: (initial: MonitorTab:PROCESS_TREE:value());
	local StringListEmitter is refreshRateOptionsEm: (initial: rateLabels);
	local IntEmitter is refreshRateIndexEm: (initial: 1);
	local EnumEmitter of ThemePreset is themePresetEm: (initial: ThemePreset:LIGHT);
	local TextEmitter is themeLabelEm: (initial: 'Light');
	local TextEmitter is themeIconEm: (initial: '');
	local TextEmitter is aboutIconEm: (initial: '');
	local BoolEmitter is aboutOpenEm: (initial: false);

	## Initializes [AppCoordinator] with [store], [processProvider], and SVG icon sources.
	replace Function is init(
		ISettingsStore is store,
		IProcessProvider is processProvider,
		String is sunIconSvg: '',
		String is moonIconSvg: '',
		String is aboutIconSvg: '',
		String is refreshIconSvg: '',
		String is pauseIconSvg: '',
		String is resumeIconSvg: '',
		String is stopIconSvg: '',
		String is killIconSvg: '',
		String is interruptIconSvg: '',
		String is reloadIconSvg: '',
		String is currentUser: '',
		Int is coreCount: 0,
		Int is selfPid: 0,
		Function(Int) is onRefreshMsChanged: local Function(Int is _ms){}
	){
		:store: store;
		:processProvider: processProvider;
		:sunIconSvg: sunIconSvg;
		:moonIconSvg: moonIconSvg;
		:selfPid: if({ selfPid > 0 }, { selfPid }, { Process():getPid() });
		actionIcons:set(key: 'pause', value: pauseIconSvg);
		actionIcons:set(key: 'resume', value: resumeIconSvg);
		actionIcons:set(key: 'stop', value: stopIconSvg);
		actionIcons:set(key: 'kill', value: killIconSvg);
		actionIcons:set(key: 'interrupt', value: interruptIconSvg);
		actionIcons:set(key: 'reload', value: reloadIconSvg);
		local [ProcessAction] is order: [
			ProcessAction:PAUSE,
			ProcessAction:RESUME,
			ProcessAction:TERMINATE,
			ProcessAction:INTERRUPT,
			ProcessAction:HANGUP,
			ProcessAction:KILL
		];
		times order:length() { (Int is i)
			local ProcessAction is a: order:get(index: i, default: ProcessAction:KILL);
			if { processProvider:supportsAction(action: a) } then {
				cachedSupportedActions:push(item: a);
			}
		}
		:currentUser: if({ currentUser:length() > 0 }, { currentUser }, { detectCurrentUser() });
		local Int is detectedCores: if({ coreCount > 0 }, { coreCount }, { Process():threadCount() });
		:coreCount: if({ detectedCores > 0 }, { detectedCores }, { 1 });
		:onRefreshMsChanged: onRefreshMsChanged;
		aboutIconEm:emit(value: aboutIconSvg);
		refreshIconEm:emit(value: refreshIconSvg);
		applySnapshot(snap: AppCoordinator:sampleSnapshot(provider: processProvider));
		applyThemeState(preset: store:loadThemePreset());
	}

	local Function of String is detectCurrentUser(){
		local Process is proc: ();
		local String is u: proc:getEnv(key: 'USER', default: '');
		if { u:length() > 0 } then { return u; }
		local String is l: proc:getEnv(key: 'LOGNAME', default: '');
		if { l:length() > 0 } then { return l; }
		return proc:getEnv(key: 'USERNAME', default: '');
	}

	## Samples all running processes and their CPU/memory metrics via [provider].
	held Function of ProcessSnapshot is sampleSnapshot(IProcessProvider is provider){
		local Int is nowMs: Time:monotonicMs();
		local Array of ProcessInfo is procs: provider:listProcesses();
		local Array of Int is cpus: Array();
		local Array of Int is mems: Array();
		procs:each(action: local Function(ProcessInfo is p){
			cpus:add(item: provider:pidCpuTimeUs(pid: p:pid));
			mems:add(item: provider:pidMemoryKb(pid: p:pid));
		});
		return ProcessSnapshot(procs: procs, cpuUs: cpus, memKb: mems, sampledAtMs: nowMs);
	}

	local Function of String is formatTenths(Int is tenths){
		local Int is t: if({ tenths < 0 }, { 0 }, { tenths });
		local Int is whole: t / 10;
		local Int is frac: t % 10;
		return "{{whole}}.{{frac}}";
	}

	local Function of String is formatTotalGb(Int is totalKb){
		local Int is kb: if({ totalKb < 0 }, { 0 }, { totalKb });
		local Int is gb: kb / 1048576;
		local Int is tenths: ((kb % 1048576) * 10) / 1048576;
		return "{{gb}}.{{tenths}} GB";
	}

	## Updates the Process Tree, Process Grid, and summary emitters from [snap], preserving collapsed state.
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
				if { dCpu > 0 } then {
					cpuTenths: dCpu / denom;
				}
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

	local Function of Int is cpuTintKind(Int is cpuTenths){
		if { cpuTenths >= 200 } then { return -1; }
		if { cpuTenths >= 20 } then { return 3; }
		if { cpuTenths >= 1 } then { return 2; }
		return 0;
	}

	local Function is emitFiltered(){
		local Boolean is showAll: processFilterIndexEm:current() == 1 || currentUser:length() == 0;
		local String is query: searchQueryEm:current();
		local Array of ProcessInfo is filteredProcs: Array();
		local Int is scopeCount: 0;
		local Int is totalCpuTenths: 0;
		local Int is totalMemKb: 0;
		local [ProcessGridRow] is gridRows: [];
		times lastSnap:procs:length() { (Int is i)
			local ProcessInfo is p: lastSnap:procs:get(index: i);
			local Boolean is scopeOk: showAll || p:user == currentUser;
			if { scopeOk } then {
				local String is pidKey: p:pid as String;
				local Int is curMemKb: lastSnap:memKb:get(index: i, default: 0);
				local Int is cpuTenths: lastCpuTenthsByPid:get(key: pidKey, default: 0);
				scopeCount: scopeCount + 1;
				totalCpuTenths: totalCpuTenths + cpuTenths;
				totalMemKb: totalMemKb + curMemKb;
				if { ProcessMatcher:matches(proc: p, query: query) } then {
					filteredProcs:add(item: p);
					local String is cpuStr: "{{formatTenths(tenths: cpuTenths)}}%";
					local String is memStr: formatMemoryKb(kb: curMemKb);
					gridRows:push(item: ProcessGridRow(
						cells: Array([pidKey, p:name, p:user, p:group, p:ppid as String, cpuStr, memStr]),
						pid: p:pid,
						ppid: p:ppid,
						cpuTenths: cpuTenths,
						memKb: curMemKb,
						rowTintKind: cpuTintKind(cpuTenths: cpuTenths)
					));
				}
			}
		}
		local Array of TreeNode is roots: ProcessTreeBuilder:build(procs: filteredProcs, collapsedIds: collapsedIds);
		local [TreeNode] is rootList: [];
		roots:each(action: local Function(TreeNode is n){
			rootList:push(item: n);
		});
		procTreeRootsEm:emit(value: rootList);
		if { totalCpuTenths > 1000 } then { totalCpuTenths: 1000; }
		procGridRowsEm:emit(value: gridRows);
		processSummaryEm:emit(value: "{{scopeCount}} · {{formatTenths(tenths: totalCpuTenths)}}% CPU · {{formatTotalGb(totalKb: totalMemKb)}}");
	}

	local Function of String is formatMemoryKb(Int is kb){
		if { kb <= 0 } then { return '0 KB'; }
		if { kb >= 1024 } then {
			local Int is mb: kb / 1024;
			local Int is tenths: ((kb % 1024) * 10) / 1024;
			return "{{mb}}.{{tenths}} MB";
		}
		return "{{kb}} KB";
	}

	local Function is applyThemeState(ThemePreset is preset){
		local Boolean is isDark: preset == ThemePreset:DARK;
		themePresetEm:emit(value: preset);
		themeLabelEm:emit(value: if({ isDark }, { 'Dark' }, { 'Light' }));
		themeIconEm:emit(value: if({ isDark }, { moonIconSvg }, { sunIconSvg }));
	}

	replace Function of StringListEmitter is tabTitles(){ tabTitlesEm }

	replace Function of IntEmitter is selectedTab(){ selectedTabEm }

	replace Function of TextEmitter is statusText(){ statusEm }

	replace Function of StringListEmitter is refreshRateOptions(){ refreshRateOptionsEm }

	replace Function of IntEmitter is refreshRateIndex(){ refreshRateIndexEm }

	replace Function of Int is refreshRateMs(){
		rateValuesMs:get(index: refreshRateIndexEm:current(), default: RefreshRate:NORMAL_1S:value())
	}

	replace Function of EnumEmitter of ThemePreset is themePreset(){ themePresetEm }

	replace Function of TextEmitter is themeLabel(){ themeLabelEm }

	replace Function of TextEmitter is themeIconSvg(){ themeIconEm }

	replace Function of TextEmitter is aboutIconSvg(){ aboutIconEm }

	replace Function of TextEmitter is refreshIconSvg(){ refreshIconEm }

	replace Function of StringListEmitter is processFilterOptions(){ processFilterOptionsEm }

	replace Function of IntEmitter is processFilterIndex(){ processFilterIndexEm }

	replace Function of TextEmitter is searchQuery(){ searchQueryEm }

	replace Function of BoolEmitter is aboutOpen(){ aboutOpenEm }

	replace Function of ListEmitter of TreeNode is processTreeRoots(){ procTreeRootsEm }

	replace Function of ListEmitter of ProcessGridRow is processGridRows(){ procGridRowsEm }

	replace Function of TextEmitter is processSummary(){ processSummaryEm }

	replace Function of [ProcessAction] is supportedActions(){ cachedSupportedActions }

	replace Function of String is actionLabel(ProcessAction is action){
		return match(on: action, when: [
			ProcessAction:PAUSE:     { 'Pause' },
			ProcessAction:RESUME:    { 'Resume' },
			ProcessAction:TERMINATE: { 'Stop' },
			ProcessAction:INTERRUPT: { 'Interrupt' },
			ProcessAction:HANGUP:    { 'Reload' },
			ProcessAction:KILL:      { 'Kill' }
		]);
	}

	replace Function of String is actionIconSvg(ProcessAction is action){
		local String is key: match(on: action, when: [
			ProcessAction:PAUSE:     { 'pause' },
			ProcessAction:RESUME:    { 'resume' },
			ProcessAction:TERMINATE: { 'stop' },
			ProcessAction:INTERRUPT: { 'interrupt' },
			ProcessAction:HANGUP:    { 'reload' },
			ProcessAction:KILL:      { 'kill' }
		]);
		return actionIcons:getString(key: key);
	}

	replace Function of BoolEmitter is confirmVisible(){ confirmVisibleEm }

	replace Function of TextEmitter is confirmTitle(){ confirmTitleEm }

	replace Function of TextEmitter is confirmMessage(){ confirmMessageEm }

	replace Function of EnumEmitter of ToastKind is confirmKind(){ confirmKindEm }

	replace Function of TextEmitter is confirmActionLabel(){ confirmActionLabelEm }

	replace Function of IntEmitter is selectedPid(){ selectedPidEm }

	replace Function is onTabChange(Int is idx){
		if { idx < 0 || idx >= titles:length() } then { return; }
		selectedTabEm:emit(value: idx);
		statusEm:emit(value: titles:get(index: idx, default: ''));
	}

	replace Function is onRefreshRateChange(Int is idx){
		if { idx < 0 || idx >= rateValuesMs:length() } then { return; }
		refreshRateIndexEm:emit(value: idx);
		local Function(Int) is cb: onRefreshMsChanged;
		cb(rateValuesMs:get(index: idx, default: RefreshRate:NORMAL_1S:value()));
	}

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

	local Function of Int is parsePid(String is raw){
		local Int is val: 0;
		local Int is n: raw:length();
		local Int is i: 0;
		while { i < n } {
			local Int is b: raw:byteAt(index: i, default: 0);
			if { b < 48 || b > 57 } then { return -1; }
			val: val * 10 + (b - 48);
			i++;
		}
		return if({ val > 0 }, { val }, { -1 });
	}

	local Function of String is processNameForPid(Int is pid){
		times lastSnap:procs:length() { (Int is i)
			local ProcessInfo is p: lastSnap:procs:get(index: i);
			if { p:pid == pid } then { return p:name; }
		}
		return '';
	}

	replace Function is onTreeNodeSelect(TreeNode is node){
		selectedPidEm:emit(value: parsePid(raw: node:id));
	}

	replace Function is onGridPidSelect(Int is pid){
		selectedPidEm:emit(value: if({ pid > 0 }, { pid }, { -1 }));
	}

	replace Function is onProcessAction(ProcessAction is action){
		local Int is pid: selectedPidEm:current();
		if { pid <= 0 } then { return; }
		if { !processProvider:supportsAction(action: action) } then { return; }
		local String is label: actionLabel(action: action);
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

	replace Function is toggleTheme(){
		local ThemePreset is next: if({ themePresetEm:current() == ThemePreset:DARK }, { ThemePreset:LIGHT }, { ThemePreset:DARK });
		applyThemeState(preset: next);
		store:saveThemePreset(preset: next);
	}

	replace Function is openAbout(){
		aboutOpenEm:emit(value: true);
	}

	replace Function is closeAbout(){
		aboutOpenEm:emit(value: false);
	}
}
