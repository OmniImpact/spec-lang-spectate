#! specunit: suite
#! Starter unit tests for spec-lang-spectate.

Class of SpecUnitTest is MainTest{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['base', 'struct', Array],
		['base', 'sys', [Process, ProcessAction, ProcessInfo]],
		['base', 'wardrobe', [ToastKind, TreeNode]],
		['specunit', [SpecUnitTest, TestScope, as Assert()]],
		['specLangSpectate', 'coordinator', AppCoordinator],
		['specLangSpectate', 'model', [ProcessGridRow, ProcessSnapshot]]
	];

	replace [Str] is testGroup: ['specLangSpectate'];
	replace TestScope is testScope: TestScope:SURFACE;

	Function is testCoordinatorTabs(){
		local FakeSettingsStore is store: ();
		local FakeProcessProvider is procProv: ();
		local AppCoordinator is coord: (store: store, processProvider: procProv);
		local [String] is titles: coord:tabTitles():current();
		Assert:areEqualInt(4, titles:length());
		Assert:areEqualString('Process Tree', titles:get(index: 0, default: ''));
		Assert:areEqualString('Process Grid', titles:get(index: 1, default: ''));
		Assert:areEqualString('Activity Monitor', titles:get(index: 2, default: ''));
		Assert:areEqualString('Disk Status', titles:get(index: 3, default: ''));
		Assert:areEqualInt(0, coord:selectedTab():current());
		Assert:areEqualString('Process Tree', coord:statusText():current());
		coord:onTabChange(idx: 2);
		Assert:areEqualInt(2, coord:selectedTab():current());
		Assert:areEqualString('Activity Monitor', coord:statusText():current());
		coord:onTabChange(idx: 99);
		Assert:areEqualInt(2, coord:selectedTab():current());
		coord:onTabChange(idx: -1);
		Assert:areEqualInt(2, coord:selectedTab():current());
	}

	Function is testThemeToggleAndPersist(){
		local FakeSettingsStore is store: (preset: ThemePreset:LIGHT);
		local FakeProcessProvider is procProv: ();
		local AppCoordinator is coord: (store: store, processProvider: procProv, sunIconSvg: '<sun/>', moonIconSvg: '<moon/>');
		Assert:isTrue(coord:themePreset():current() == ThemePreset:LIGHT);
		Assert:areEqualString('Light', coord:themeLabel():current());
		Assert:areEqualString('<sun/>', coord:themeIconSvg():current());

		coord:toggleTheme();
		Assert:isTrue(coord:themePreset():current() == ThemePreset:DARK);
		Assert:areEqualString('Dark', coord:themeLabel():current());
		Assert:areEqualString('<moon/>', coord:themeIconSvg():current());
		Assert:isTrue(store:savedPreset == ThemePreset:DARK);

		coord:toggleTheme();
		Assert:isTrue(coord:themePreset():current() == ThemePreset:LIGHT);
		Assert:areEqualString('Light', coord:themeLabel():current());
		Assert:areEqualString('<sun/>', coord:themeIconSvg():current());
		Assert:isTrue(store:savedPreset == ThemePreset:LIGHT);
	}

	Function is testAboutDialogState(){
		local FakeSettingsStore is store: ();
		local FakeProcessProvider is procProv: ();
		local AppCoordinator is coord: (store: store, processProvider: procProv, aboutIconSvg: '<about/>');
		Assert:isFalse(coord:aboutOpen():current());
		Assert:areEqualString('<about/>', coord:aboutIconSvg():current());
		coord:openAbout();
		Assert:isTrue(coord:aboutOpen():current());
		coord:closeAbout();
		Assert:isFalse(coord:aboutOpen():current());
	}

	Function is testProcessTreeHierarchy(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'init', user: 'root', group: 'root'),
			ProcessInfo(pid: 10, ppid: 1, name: 'shell', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 20, ppid: 10, name: 'spectate', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 99, ppid: 50, name: 'orphan', user: 'nobody', group: 'nogroup')
		]);
		local AppCoordinator is coord: (store: FakeSettingsStore(), processProvider: FakeProcessProvider(procs: procs));
		local [TreeNode] is roots: coord:processTreeRoots():current();
		Assert:areEqualInt(2, roots:length());
		local TreeNode is initNode: roots:get(index: 0, default: TreeNode());
		Assert:areEqualString('init', initNode:label);
		Assert:areEqualInt(3, initNode:columns:length());
		Assert:areEqualString('root', initNode:columns:get(index: 0, default: ''));
		Assert:areEqualString('root', initNode:columns:get(index: 1, default: ''));
		Assert:areEqualString('1', initNode:columns:get(index: 2, default: ''));
		Assert:isTrue(initNode:expandable);
		Assert:areEqualInt(1, initNode:children:length());
		local TreeNode is shellNode: initNode:children:get(index: 0);
		Assert:areEqualString('shell', shellNode:label);
		Assert:areEqualInt(1, shellNode:children:length());
		Assert:areEqualString('spectate', shellNode:children:get(index: 0):label);
		Assert:areEqualString('daniel', shellNode:children:get(index: 0):columns:get(index: 0, default: ''));
		Assert:areEqualString('20', shellNode:children:get(index: 0):columns:get(index: 2, default: ''));
		Assert:areEqualString('orphan', roots:get(index: 1, default: TreeNode()):label);
		local [ProcessGridRow] is rows: coord:processGridRows():current();
		Assert:areEqualInt(4, rows:length());
		local ProcessGridRow is gr0: rows:get(index: 0, default: ProcessGridRow());
		local Array of String is r0: gr0:cells;
		Assert:areEqualInt(7, r0:length());
		Assert:areEqualString('1', r0:get(index: 0, default: ''));
		Assert:areEqualString('init', r0:get(index: 1, default: ''));
		Assert:areEqualString('root', r0:get(index: 2, default: ''));
		Assert:areEqualString('root', r0:get(index: 3, default: ''));
		Assert:areEqualString('0', r0:get(index: 4, default: ''));
		Assert:areEqualString('0.0%', r0:get(index: 5, default: ''));
		Assert:areEqualString('2.5 MB', r0:get(index: 6, default: ''));
		Assert:areEqualInt(1, gr0:pid);
		Assert:areEqualInt(0, gr0:ppid);
		Assert:areEqualInt(0, gr0:cpuTenths);
		Assert:areEqualInt(2560, gr0:memKb);
	}

	Function is testListProcessesContainsSelf(){
		local Process is proc: ();
		local Int is selfPid: proc:getPid();
		local Array of ProcessInfo is procs: proc:listProcesses();
		Assert:isTrue(procs:length() > 0);
		local Boolean is foundSelf: false;
		procs:each(action: local Function(ProcessInfo is p){
			if { p:pid == selfPid } then {
				foundSelf: true;
				if { !Process:isWindows } then {
					Assert:isTrue(p:user:length() > 0);
					Assert:isTrue(p:group:length() > 0);
				}
			}
		});
		Assert:isTrue(foundSelf);
	}

	Function is testRefreshRateSelection(){
		local AppCoordinator is coord: (store: FakeSettingsStore(), processProvider: FakeProcessProvider());
		local [String] is opts: coord:refreshRateOptions():current();
		Assert:areEqualInt(5, opts:length());
		Assert:areEqualString('0.5s', opts:get(index: 0, default: ''));
		Assert:areEqualString('10s', opts:get(index: 4, default: ''));
		Assert:areEqualInt(1, coord:refreshRateIndex():current());
		Assert:areEqualInt(1000, coord:refreshRateMs());
		coord:onRefreshRateChange(idx: 0);
		Assert:areEqualInt(500, coord:refreshRateMs());
		coord:onRefreshRateChange(idx: 4);
		Assert:areEqualInt(10000, coord:refreshRateMs());
		coord:onRefreshRateChange(idx: 99);
		Assert:areEqualInt(10000, coord:refreshRateMs());
		coord:onRefreshRateChange(idx: -1);
		Assert:areEqualInt(10000, coord:refreshRateMs());
	}

	Function is testSnapshotRefreshPreservesCollapsed(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'init', user: 'root', group: 'root'),
			ProcessInfo(pid: 10, ppid: 1, name: 'shell', user: 'daniel', group: 'daniel')
		]);
		local AppCoordinator is coord: (store: FakeSettingsStore(), processProvider: FakeProcessProvider(procs: procs), coreCount: 2);
		local ProcessSnapshot is baseSnap: (
			procs: procs,
			cpuUs: Array([1000000, 100000]),
			memKb: Array([1048576, 524288]),
			sampledAtMs: 1000
		);
		coord:applySnapshot(snap: baseSnap);
		local TreeNode is first: coord:processTreeRoots():current():get(index: 0, default: TreeNode());
		Assert:isTrue(first:expanded);
		first:expanded: false;
		coord:onTreeNodeToggle(node: first);

		# 1s elapsed on 2 cores: pid 1 used 0.5s (= 25.0%), pid 10 used 0.2s (= 10.0%), total = 35.0%
		local ProcessSnapshot is snap: (
			procs: procs,
			cpuUs: Array([1500000, 300000]),
			memKb: Array([1048576, 524288]),
			sampledAtMs: 2000
		);
		coord:applySnapshot(snap: snap);
		local TreeNode is refreshed: coord:processTreeRoots():current():get(index: 0, default: TreeNode());
		Assert:isFalse(refreshed:expanded);
		local ProcessGridRow is gr0: coord:processGridRows():current():get(index: 0, default: ProcessGridRow());
		local Array of String is r0: gr0:cells;
		Assert:areEqualString('25.0%', r0:get(index: 5, default: ''));
		Assert:areEqualString('1024.0 MB', r0:get(index: 6, default: ''));
		Assert:areEqualInt(250, gr0:cpuTenths);
		Assert:areEqualInt(1048576, gr0:memKb);
		Assert:areEqualInt(-1, gr0:rowTintKind);
		local ProcessGridRow is gr1: coord:processGridRows():current():get(index: 1, default: ProcessGridRow());
		local Array of String is r1: gr1:cells;
		Assert:areEqualString('10.0%', r1:get(index: 5, default: ''));
		Assert:areEqualInt(100, gr1:cpuTenths);
		Assert:areEqualInt(524288, gr1:memKb);
		Assert:areEqualInt(3, gr1:rowTintKind);
		Assert:areEqualString('2 · 35.0% CPU · 1.5 GB', coord:processSummary():current());
	}

	Function is testCpuTintBands(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'idle', user: 'root', group: 'root'),
			ProcessInfo(pid: 2, ppid: 0, name: 'low', user: 'root', group: 'root'),
			ProcessInfo(pid: 3, ppid: 0, name: 'mod', user: 'root', group: 'root'),
			ProcessInfo(pid: 4, ppid: 0, name: 'high', user: 'root', group: 'root')
		]);
		local AppCoordinator is coord: (store: FakeSettingsStore(), processProvider: FakeProcessProvider(procs: procs), coreCount: 1);
		coord:applySnapshot(snap: ProcessSnapshot(procs: procs, cpuUs: Array([0, 0, 0, 0]), memKb: Array([0, 0, 0, 0]), sampledAtMs: 1000));
		# 1s elapsed on 1 core: 0.0%, 0.5%, 5.0%, 25.0%
		coord:applySnapshot(snap: ProcessSnapshot(procs: procs, cpuUs: Array([0, 5000, 50000, 250000]), memKb: Array([0, 0, 0, 0]), sampledAtMs: 2000));
		local [ProcessGridRow] is rows: coord:processGridRows():current();
		Assert:areEqualInt(0, rows:get(index: 0, default: ProcessGridRow()):rowTintKind);
		Assert:areEqualInt(2, rows:get(index: 1, default: ProcessGridRow()):rowTintKind);
		Assert:areEqualInt(3, rows:get(index: 2, default: ProcessGridRow()):rowTintKind);
		Assert:areEqualInt(-1, rows:get(index: 3, default: ProcessGridRow()):rowTintKind);
	}

	Function is testProcessActionsAndConfirmation(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 100, ppid: 1, name: 'worker', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 200, ppid: 1, name: 'spectate', user: 'daniel', group: 'daniel')
		]);
		local FakeProcessProvider is prov: (procs: procs, supportedMask: 2 | 4 | 8);
		local AppCoordinator is coord: (store: FakeSettingsStore(), processProvider: prov, selfPid: 200, coreCount: 1);
		Assert:areEqualInt(3, coord:supportedActions():length());
		Assert:isTrue(coord:supportedActions():get(index: 0, default: ProcessAction:KILL) == ProcessAction:PAUSE);
		Assert:isTrue(coord:supportedActions():get(index: 1, default: ProcessAction:KILL) == ProcessAction:RESUME);
		Assert:isTrue(coord:supportedActions():get(index: 2, default: ProcessAction:KILL) == ProcessAction:KILL);

		# No process selected: action does not open confirmation toast.
		coord:onProcessAction(action: ProcessAction:KILL);
		Assert:isFalse(coord:confirmVisible():current());

		# Normal target: confirmation toast opens and dispatches on confirm.
		coord:onGridPidSelect(pid: 100);
		Assert:areEqualInt(100, coord:selectedPid():current());
		coord:onProcessAction(action: ProcessAction:PAUSE);
		Assert:isTrue(coord:confirmVisible():current());
		Assert:areEqualString('Pause process?', coord:confirmTitle():current());
		Assert:areEqualString('Pause', coord:confirmActionLabel():current());
		Assert:isTrue(coord:confirmKind():current() == ToastKind:WARNING);
		coord:cancelPendingAction();
		Assert:isFalse(coord:confirmVisible():current());
		Assert:areEqualInt(0, prov:lastActionPid);

		coord:onProcessAction(action: ProcessAction:KILL);
		Assert:isTrue(coord:confirmVisible():current());
		Assert:isTrue(coord:confirmKind():current() == ToastKind:ERROR);
		coord:confirmPendingAction();
		Assert:isFalse(coord:confirmVisible():current());
		Assert:areEqualInt(100, prov:lastActionPid);
		Assert:isTrue(prov:lastAction == ProcessAction:KILL);

		# Self-targeting: explicit warning text and ERROR severity.
		coord:onGridPidSelect(pid: 200);
		coord:onProcessAction(action: ProcessAction:PAUSE);
		Assert:isTrue(coord:confirmVisible():current());
		Assert:areEqualString('Pause Spectate?', coord:confirmTitle():current());
		Assert:isTrue(coord:confirmKind():current() == ToastKind:ERROR);
		Assert:isTrue(coord:confirmMessage():current():contains(needle: 'Spectate itself'));
		coord:cancelPendingAction();

		# Selected process exits: selection clears on next snapshot.
		coord:applySnapshot(snap: ProcessSnapshot(procs: Array([procs:get(index: 0)]), cpuUs: Array([0]), memKb: Array([0]), sampledAtMs: 5000));
		Assert:areEqualInt(-1, coord:selectedPid():current());
	}

	Function is testSearchFilterWithLevenshtein(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'systemd', user: 'root', group: 'root'),
			ProcessInfo(pid: 42, ppid: 1, name: 'spectate', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 99, ppid: 1, name: 'firefox-esr', user: 'daniel', group: 'daniel')
		]);
		local AppCoordinator is coord: (store: FakeSettingsStore(), processProvider: FakeProcessProvider(procs: procs), coreCount: 1);
		Assert:areEqualInt(3, coord:processGridRows():current():length());

		# Case-insensitive substring (summary count stays at scope total 3)
		coord:onSearchQueryChange(query: 'SPEC');
		Assert:areEqualInt(1, coord:processGridRows():current():length());
		Assert:areEqualString('spectate', coord:processGridRows():current():get(index: 0, default: ProcessGridRow()):cells:get(index: 1, default: ''));
		Assert:areEqualString('3 · 0.0% CPU · 0.0 GB', coord:processSummary():current());

		# Typo matched via Levenshtein distance
		coord:onSearchQueryChange(query: 'spctat');
		Assert:areEqualInt(1, coord:processGridRows():current():length());
		Assert:areEqualString('spectate', coord:processGridRows():current():get(index: 0, default: ProcessGridRow()):cells:get(index: 1, default: ''));

		# Prefix fuzzy match for longer process name
		coord:onSearchQueryChange(query: 'firfx');
		Assert:areEqualInt(1, coord:processGridRows():current():length());
		Assert:areEqualString('firefox-esr', coord:processGridRows():current():get(index: 0, default: ProcessGridRow()):cells:get(index: 1, default: ''));

		# PID substring match
		coord:onSearchQueryChange(query: '42');
		Assert:areEqualInt(1, coord:processGridRows():current():length());
		Assert:areEqualInt(42, coord:processGridRows():current():get(index: 0, default: ProcessGridRow()):pid);

		# Empty query restores all processes
		coord:onSearchQueryChange(query: '');
		Assert:areEqualInt(3, coord:processGridRows():current():length());
	}

	Function is testProcessFilter(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'init', user: 'root', group: 'root'),
			ProcessInfo(pid: 10, ppid: 1, name: 'shell', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 20, ppid: 10, name: 'spectate', user: 'daniel', group: 'daniel')
		]);
		local AppCoordinator is coord: (store: FakeSettingsStore(), processProvider: FakeProcessProvider(procs: procs), currentUser: 'daniel', coreCount: 1);
		local [String] is opts: coord:processFilterOptions():current();
		Assert:areEqualInt(2, opts:length());
		Assert:areEqualString('User Processes', opts:get(index: 0, default: ''));
		Assert:areEqualString('System Processes', opts:get(index: 1, default: ''));
		Assert:areEqualInt(1, coord:processFilterIndex():current());
		Assert:areEqualInt(3, coord:processGridRows():current():length());

		coord:onProcessFilterChange(idx: 0);
		Assert:areEqualInt(0, coord:processFilterIndex():current());
		Assert:areEqualInt(2, coord:processGridRows():current():length());
		Assert:areEqualInt(1, coord:processTreeRoots():current():length());
		Assert:areEqualString('2 · 0.0% CPU · 0.0 GB', coord:processSummary():current());

		coord:onProcessFilterChange(idx: 1);
		Assert:areEqualInt(3, coord:processGridRows():current():length());
		Assert:areEqualString('3 · 0.0% CPU · 0.0 GB', coord:processSummary():current());

		coord:onProcessFilterChange(idx: 99);
		Assert:areEqualInt(1, coord:processFilterIndex():current());
	}
}

Class of ISettingsStore is FakeSettingsStore{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['specLangSpectate', 'coordinator', 'interfaces', ISettingsStore]
	];

	ThemePreset is preset: ThemePreset:LIGHT;
	ThemePreset is savedPreset: ThemePreset:LIGHT;

	replace Function of ThemePreset is loadThemePreset(){ preset }

	replace Function is saveThemePreset(ThemePreset is preset){
		savedPreset: preset;
	}
}

Class of IProcessProvider is FakeProcessProvider{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [ProcessAction, ProcessInfo]],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessProvider]
	];

	Array of ProcessInfo is procs: Array();
	Int is supportedMask: 63;
	Int is lastActionPid: 0;
	ProcessAction is lastAction: ProcessAction:TERMINATE;

	replace Function of Array of ProcessInfo is listProcesses(){ procs }

	replace Function of Int is pidMemoryKb(Int is pid){
		if { pid == 1 } then { return 2560; }
		return 0;
	}

	replace Function of Int is pidCpuTimeUs(Int is pid){
		if { pid == 1 } then { return 1200000; }
		return 0;
	}

	replace Function of Boolean is supportsAction(ProcessAction is action){
		return (supportedMask & action:value()) != 0;
	}

	replace Function of Boolean is sendAction(Int is pid, ProcessAction is action){
		lastActionPid: pid;
		lastAction: action;
		return true;
	}
}
