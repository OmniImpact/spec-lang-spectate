#! specunit: suite
#! Unit tests for Spectate coordinators and live OS providers.

Class of SpecUnitTest is MainTest{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['base', 'struct', Array],
		['base', 'sys', [Disk, DiskIoStats, DiskPartition, GpuStats, HardwareInfo, MemoryStats, Process, ProcessAction, ProcessInfo]],
		['base', 'wardrobe', [TableRow, ToastKind, TreeNode]],
		['specunit', [SpecUnitTest, TestScope, as Assert()]],
		['specLangSpectate', 'coordinator', [ActivityCoordinator, DiskCoordinator, ProcessCoordinator, ShellCoordinator]],
		['specLangSpectate', 'model', [CoreCpuSnapshot, DiskIoRow, DiskSnapshot, DiskVolumeRow, ProcessSnapshot]]
	];

	replace [Str] is testGroup: ['specLangSpectate'];
	replace TestScope is testScope: TestScope:SURFACE;

	Function is testCoordinatorTabs(){
		local ShellCoordinator is shell: (store: FakeSettingsStore());
		local [String] is titles: shell:tabTitles():current();
		Assert:areEqualInt(4, titles:length());
		Assert:areEqualString('Process Tree', titles:get(index: 0, default: ''));
		Assert:areEqualString('Process Grid', titles:get(index: 1, default: ''));
		Assert:areEqualString('Activity Monitor', titles:get(index: 2, default: ''));
		Assert:areEqualString('Disk Status', titles:get(index: 3, default: ''));
		Assert:areEqualInt(0, shell:selectedTab():current());
		shell:onTabChange(idx: 2);
		Assert:areEqualInt(2, shell:selectedTab():current());
		shell:onTabChange(idx: 99);
		Assert:areEqualInt(2, shell:selectedTab():current());
		shell:onTabChange(idx: -1);
		Assert:areEqualInt(2, shell:selectedTab():current());
	}

	Function is testThemeToggleAndPersist(){
		local FakeSettingsStore is store: (preset: ThemePreset:LIGHT);
		local ShellCoordinator is shell: (store: store);
		Assert:isTrue(shell:themePreset():current() == ThemePreset:LIGHT);
		Assert:areEqualString('Light', shell:themeLabel():current());

		shell:toggleTheme();
		Assert:isTrue(shell:themePreset():current() == ThemePreset:DARK);
		Assert:areEqualString('Dark', shell:themeLabel():current());
		Assert:isTrue(store:savedPreset == ThemePreset:DARK);

		shell:toggleTheme();
		Assert:isTrue(shell:themePreset():current() == ThemePreset:LIGHT);
		Assert:areEqualString('Light', shell:themeLabel():current());
		Assert:isTrue(store:savedPreset == ThemePreset:LIGHT);
	}

	Function is testAboutDialogState(){
		local ShellCoordinator is shell: (store: FakeSettingsStore());
		Assert:isFalse(shell:aboutOpen():current());
		shell:openAbout();
		Assert:isTrue(shell:aboutOpen():current());
		shell:closeAbout();
		Assert:isFalse(shell:aboutOpen():current());
	}

	Function is testRefreshRateSelection(){
		local ShellCoordinator is shell: (store: FakeSettingsStore());
		local [String] is opts: shell:refreshRateOptions():current();
		Assert:areEqualInt(6, opts:length());
		Assert:areEqualString('0.2s', opts:get(index: 0, default: ''));
		Assert:areEqualString('0.5s', opts:get(index: 1, default: ''));
		Assert:areEqualString('10s', opts:get(index: 5, default: ''));
		Assert:areEqualInt(2, shell:refreshRateIndex():current());
		Assert:areEqualInt(1000, shell:refreshRateMs());
		shell:onRefreshRateChange(idx: 0);
		Assert:areEqualInt(200, shell:refreshRateMs());
		shell:onRefreshRateChange(idx: 1);
		Assert:areEqualInt(500, shell:refreshRateMs());
		shell:onRefreshRateChange(idx: 5);
		Assert:areEqualInt(10000, shell:refreshRateMs());
		shell:onRefreshRateChange(idx: 99);
		Assert:areEqualInt(10000, shell:refreshRateMs());
		shell:onRefreshRateChange(idx: -1);
		Assert:areEqualInt(10000, shell:refreshRateMs());
	}

	Function is testProcessTreeHierarchy(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'init', user: 'root', group: 'root'),
			ProcessInfo(pid: 10, ppid: 1, name: 'shell', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 20, ppid: 10, name: 'spectate', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 99, ppid: 50, name: 'orphan', user: 'nobody', group: 'nogroup')
		]);
		local ProcessCoordinator is proc: (processProvider: FakeProcessProvider(procs: procs));
		local [TreeNode] is roots: proc:processTreeRoots():current();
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
		local [TableRow] is rows: proc:processGridRows():current();
		Assert:areEqualInt(4, rows:length());
		local TableRow is tr0: rows:get(index: 0, default: TableRow());
		local Array of String is r0: tr0:cells;
		Assert:areEqualInt(7, r0:length());
		Assert:areEqualString('1', r0:get(index: 0, default: ''));
		Assert:areEqualString('init', r0:get(index: 1, default: ''));
		Assert:areEqualString('root', r0:get(index: 2, default: ''));
		Assert:areEqualString('root', r0:get(index: 3, default: ''));
		Assert:areEqualString('0', r0:get(index: 4, default: ''));
		Assert:areEqualString('0.0%', r0:get(index: 5, default: ''));
		Assert:areEqualString('2.5 MB', r0:get(index: 6, default: ''));
		Assert:areEqualString('1', tr0:rowKey);
		Assert:areEqualInt(1, tr0:sortNums:get(index: 0, default: 0));
		Assert:areEqualInt(0, tr0:sortNums:get(index: 4, default: 0));
		Assert:areEqualInt(0, tr0:sortNums:get(index: 5, default: 0));
		Assert:areEqualInt(2560, tr0:sortNums:get(index: 6, default: 0));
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

	Function is testSnapshotRefreshPreservesCollapsed(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'init', user: 'root', group: 'root'),
			ProcessInfo(pid: 10, ppid: 1, name: 'shell', user: 'daniel', group: 'daniel')
		]);
		local ProcessCoordinator is proc: (processProvider: FakeProcessProvider(procs: procs, cores: 2));
		local ProcessSnapshot is baseSnap: (
			procs: procs,
			cpuUs: Array([1000000, 100000]),
			memKb: Array([1048576, 524288]),
			sampledAtMs: 1000
		);
		proc:applySnapshot(snap: baseSnap);
		local TreeNode is first: proc:processTreeRoots():current():get(index: 0, default: TreeNode());
		Assert:isTrue(first:expanded);
		first:expanded: false;
		proc:onTreeNodeToggle(node: first);

		# 1s elapsed on 2 cores: pid 1 used 0.5s (= 25.0%), pid 10 used 0.2s (= 10.0%), total = 35.0%
		local ProcessSnapshot is snap: (
			procs: procs,
			cpuUs: Array([1500000, 300000]),
			memKb: Array([1048576, 524288]),
			sampledAtMs: 2000
		);
		proc:applySnapshot(snap: snap);
		local TreeNode is refreshed: proc:processTreeRoots():current():get(index: 0, default: TreeNode());
		Assert:isFalse(refreshed:expanded);
		local TableRow is tr0: proc:processGridRows():current():get(index: 0, default: TableRow());
		Assert:areEqualString('25.0%', tr0:cells:get(index: 5, default: ''));
		Assert:areEqualString('1024.0 MB', tr0:cells:get(index: 6, default: ''));
		Assert:areEqualInt(250, tr0:sortNums:get(index: 5, default: 0));
		Assert:areEqualInt(1048576, tr0:sortNums:get(index: 6, default: 0));
		Assert:areEqualInt(-1, tr0:rowTintKind);
		local TableRow is tr1: proc:processGridRows():current():get(index: 1, default: TableRow());
		Assert:areEqualString('10.0%', tr1:cells:get(index: 5, default: ''));
		Assert:areEqualInt(100, tr1:sortNums:get(index: 5, default: 0));
		Assert:areEqualInt(524288, tr1:sortNums:get(index: 6, default: 0));
		Assert:areEqualInt(3, tr1:rowTintKind);
		Assert:areEqualString('2 · 35.0% CPU · 1.5 GB', proc:processSummary():current());
	}

	Function is testCpuTintBands(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'idle', user: 'root', group: 'root'),
			ProcessInfo(pid: 2, ppid: 0, name: 'low', user: 'root', group: 'root'),
			ProcessInfo(pid: 3, ppid: 0, name: 'mod', user: 'root', group: 'root'),
			ProcessInfo(pid: 4, ppid: 0, name: 'high', user: 'root', group: 'root')
		]);
		local ProcessCoordinator is proc: (processProvider: FakeProcessProvider(procs: procs, cores: 1));
		proc:applySnapshot(snap: ProcessSnapshot(procs: procs, cpuUs: Array([0, 0, 0, 0]), memKb: Array([0, 0, 0, 0]), sampledAtMs: 1000));
		# 1s elapsed on 1 core: 0.0%, 0.5%, 5.0%, 25.0%
		proc:applySnapshot(snap: ProcessSnapshot(procs: procs, cpuUs: Array([0, 5000, 50000, 250000]), memKb: Array([0, 0, 0, 0]), sampledAtMs: 2000));
		local [TableRow] is rows: proc:processGridRows():current();
		Assert:areEqualInt(0, rows:get(index: 0, default: TableRow()):rowTintKind);
		Assert:areEqualInt(2, rows:get(index: 1, default: TableRow()):rowTintKind);
		Assert:areEqualInt(3, rows:get(index: 2, default: TableRow()):rowTintKind);
		Assert:areEqualInt(-1, rows:get(index: 3, default: TableRow()):rowTintKind);
	}

	Function is testProcessActionsAndConfirmation(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 100, ppid: 1, name: 'worker', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 200, ppid: 1, name: 'spectate', user: 'daniel', group: 'daniel')
		]);
		local FakeProcessProvider is prov: (procs: procs, supportedMask: 2 | 4 | 8, myPid: 200, cores: 1);
		local ProcessCoordinator is proc: (processProvider: prov);
		Assert:areEqualInt(3, proc:supportedActions():length());
		Assert:isTrue(proc:supportedActions():get(index: 0, default: ProcessAction:KILL) == ProcessAction:PAUSE);
		Assert:isTrue(proc:supportedActions():get(index: 1, default: ProcessAction:KILL) == ProcessAction:RESUME);
		Assert:isTrue(proc:supportedActions():get(index: 2, default: ProcessAction:KILL) == ProcessAction:KILL);

		proc:onProcessAction(action: ProcessAction:KILL);
		Assert:isFalse(proc:confirmVisible():current());

		proc:onGridKeySelect(key: '100');
		Assert:areEqualInt(100, proc:selectedPid():current());
		proc:onProcessAction(action: ProcessAction:PAUSE);
		Assert:isTrue(proc:confirmVisible():current());
		Assert:areEqualString('Pause process?', proc:confirmTitle():current());
		Assert:areEqualString('Pause', proc:confirmActionLabel():current());
		Assert:isTrue(proc:confirmKind():current() == ToastKind:WARNING);
		proc:cancelPendingAction();
		Assert:isFalse(proc:confirmVisible():current());
		Assert:areEqualInt(0, prov:lastActionPid);

		proc:onProcessAction(action: ProcessAction:KILL);
		Assert:isTrue(proc:confirmVisible():current());
		Assert:isTrue(proc:confirmKind():current() == ToastKind:ERROR);
		proc:confirmPendingAction();
		Assert:isFalse(proc:confirmVisible():current());
		Assert:areEqualInt(100, prov:lastActionPid);
		Assert:isTrue(prov:lastAction == ProcessAction:KILL);

		proc:onGridKeySelect(key: '200');
		proc:onProcessAction(action: ProcessAction:PAUSE);
		Assert:isTrue(proc:confirmVisible():current());
		Assert:areEqualString('Pause Spectate?', proc:confirmTitle():current());
		Assert:isTrue(proc:confirmKind():current() == ToastKind:ERROR);
		Assert:isTrue(proc:confirmMessage():current():contains(needle: 'Spectate itself'));
		proc:cancelPendingAction();

		proc:applySnapshot(snap: ProcessSnapshot(procs: Array([procs:get(index: 0)]), cpuUs: Array([0]), memKb: Array([0]), sampledAtMs: 5000));
		Assert:areEqualInt(-1, proc:selectedPid():current());
	}

	Function is testSearchFilterWithLevenshtein(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'systemd', user: 'root', group: 'root'),
			ProcessInfo(pid: 42, ppid: 1, name: 'spectate', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 99, ppid: 1, name: 'firefox-esr', user: 'daniel', group: 'daniel')
		]);
		local ProcessCoordinator is proc: (processProvider: FakeProcessProvider(procs: procs, cores: 1));
		Assert:areEqualInt(3, proc:processGridRows():current():length());

		proc:onSearchQueryChange(query: 'SPEC');
		Assert:areEqualInt(1, proc:processGridRows():current():length());
		Assert:areEqualString('spectate', proc:processGridRows():current():get(index: 0, default: TableRow()):cells:get(index: 1, default: ''));
		Assert:areEqualString('3 · 0.0% CPU · 0.0 GB', proc:processSummary():current());

		proc:onSearchQueryChange(query: 'spctat');
		Assert:areEqualInt(1, proc:processGridRows():current():length());
		Assert:areEqualString('spectate', proc:processGridRows():current():get(index: 0, default: TableRow()):cells:get(index: 1, default: ''));

		proc:onSearchQueryChange(query: 'firfx');
		Assert:areEqualInt(1, proc:processGridRows():current():length());
		Assert:areEqualString('firefox-esr', proc:processGridRows():current():get(index: 0, default: TableRow()):cells:get(index: 1, default: ''));

		proc:onSearchQueryChange(query: '42');
		Assert:areEqualInt(1, proc:processGridRows():current():length());
		Assert:areEqualString('42', proc:processGridRows():current():get(index: 0, default: TableRow()):rowKey);

		proc:onSearchQueryChange(query: '');
		Assert:areEqualInt(3, proc:processGridRows():current():length());
	}

	Function is testActivityWindowPopoverAndCoreBars(){
		local ActivityCoordinator is act: (
			coreCpuProvider: FakeCoreCpuProvider(),
			memoryProvider: FakeMemoryProvider(),
			gpuProvider: FakeGpuProvider(),
			cpuTempProvider: FakeCpuTempProvider(tempC: 60.0),
			settingsStore: FakeSettingsStore(),
			refreshMs: 1000
		);
		Assert:areEqualString('30s', act:cpuWindowLabel():current());
		Assert:isFalse(act:cpuPopoverOpen():current());
		Assert:isFalse(act:showCoreBars():current());
		act:toggleWindowPopover();
		Assert:isTrue(act:cpuPopoverOpen():current());
		act:applyWindowSeconds(raw: '12');
		Assert:isFalse(act:cpuPopoverOpen():current());
		Assert:areEqualString('12s', act:cpuWindowLabel():current());
		Assert:areEqualInt(12, act:maxSamples());
		act:toggleCoreBars();
		Assert:isTrue(act:showCoreBars():current());
		act:applySnapshot(snap: CoreCpuSnapshot(coreTotals: Array([1000, 1000]), coreIdles: Array([800, 500]), sampledAtMs: 1000));
		act:applySnapshot(snap: CoreCpuSnapshot(coreTotals: Array([2000, 2000]), coreIdles: Array([1300, 1000]), sampledAtMs: 2000));
		Assert:areEqualInt(2, act:cpuSeries():current():length());
		Assert:areEqualInt(2, act:cpuCoreBars():current():length());
	}

	Function is testMemoryAndGpuSeries(){
		local ActivityCoordinator is act: (
			coreCpuProvider: FakeCoreCpuProvider(),
			memoryProvider: FakeMemoryProvider(),
			gpuProvider: FakeGpuProvider(),
			cpuTempProvider: FakeCpuTempProvider(tempC: 60.0),
			settingsStore: FakeSettingsStore(),
			refreshMs: 1000
		);
		# No GPU present -> GPU charts remain empty.
		Assert:areEqualInt(0, act:gpuUsageSeries():current():length());
		Assert:areEqualInt(0, act:gpuMemorySeries():current():length());
		# Memory snapshot -> 3 stacked series (Used, Buffers, Cached).
		act:applyMemorySnapshot(snap: MemoryStats(totalKb: 10000, freeKb: 4000, availableKb: 6000, buffersKb: 1000, cachedKb: 2000));
		Assert:areEqualInt(3, act:memorySeries():current():length());
		# GPU present with VRAM -> both GPU charts emit 1 series.
		act:applyGpuSnapshot(snap: GpuStats(present: true, usagePct: 42.0, vramUsedBytes: 1024, vramTotalBytes: 4096));
		Assert:areEqualInt(1, act:gpuUsageSeries():current():length());
		Assert:areEqualInt(1, act:gpuMemorySeries():current():length());
	}

	Function is testCpuTempToggleAndUnit(){
		local FakeSettingsStore is st: ();
		local ActivityCoordinator is act: (
			coreCpuProvider: FakeCoreCpuProvider(),
			memoryProvider: FakeMemoryProvider(),
			gpuProvider: FakeGpuProvider(),
			cpuTempProvider: FakeCpuTempProvider(tempC: 62.0),
			settingsStore: st,
			refreshMs: 1000
		);
		Assert:isFalse(act:showCpuTemp():current());
		Assert:areEqualString('62.0°C', act:cpuTempLabel():current());
		act:toggleCpuTemp();
		Assert:isTrue(act:showCpuTemp():current());
		Assert:isTrue(st:savedShowCpuTemp);
		act:toggleTempUnit();
		Assert:isTrue(st:savedTempUnitF);
		Assert:areEqualString('143.6°F', act:cpuTempLabel():current());
	}

	Function is testShellSettingsPersistenceAndHardwareTitles(){
		local FakeSettingsStore is st: (preset: ThemePreset:DARK, refreshMs: 200, selectedTab: 2, windowSec: 45, showCoreBars: true);
		local ShellCoordinator is shell: (store: st);
		Assert:isTrue(shell:isDarkTheme():current());
		Assert:isFalse(shell:isLightTheme():current());
		Assert:areEqualInt(200, shell:refreshRateMs());
		Assert:areEqualInt(2, shell:selectedTab():current());
		shell:onTabChange(idx: 3);
		Assert:areEqualInt(3, st:savedSelectedTab);
		shell:onRefreshRateChange(idx: 1);
		Assert:areEqualInt(500, st:savedRefreshMs);

		local ActivityCoordinator is act: (
			coreCpuProvider: FakeCoreCpuProvider(),
			memoryProvider: FakeMemoryProvider(),
			gpuProvider: FakeGpuProvider(),
			cpuTempProvider: FakeCpuTempProvider(tempC: 55.0),
			settingsStore: st,
			hardwareInfo: HardwareInfo(cpuModel: 'TestCPU', gpuModel: 'TestGPU', osName: 'TestOS 1.0'),
			refreshMs: 1000
		);
		Assert:areEqualString('45s', act:cpuWindowLabel():current());
		Assert:isTrue(act:showCoreBars():current());
		Assert:areEqualString('TestOS 1.0', act:cpuSummary():current());
		Assert:areEqualString('GPU Usage · TestGPU', act:gpuUsageTitle():current());
	}

	Function is testDiskSnapshotGroupingAndDeltas(){
		local Array of DiskPartition is parts: Array([
			DiskPartition(device: '/dev/nvme0n1p2', mount: '/', fsType: 'ext4', totalBytes: 107374182400, usedBytes: 53687091200, availBytes: 53687091200)
		]);
		local FakeDiskProvider is diskProv: (partitions: parts, hasIo: true);
		local DiskCoordinator is disk: (diskProvider: diskProv);
		local Array of DiskIoStats is io0: Array([
			DiskIoStats(device: 'nvme0n1', reads: 100, writes: 50, readBytes: 0, writeBytes: 0, ioMs: 1000),
			DiskIoStats(device: 'sda', reads: 10, writes: 5, readBytes: 0, writeBytes: 0, ioMs: 0)
		]);
		disk:applySnapshot(snap: DiskSnapshot(partitions: parts, ioStats: io0, sampledAtMs: 1000));
		# 1s elapsed: nvme0n1 matches /dev/nvme0n1p2 via parent strip; sda is unmatched.
		local Array of DiskIoStats is io1: Array([
			DiskIoStats(device: 'nvme0n1', reads: 120, writes: 60, readBytes: 10485760, writeBytes: 5242880, ioMs: 1250),
			DiskIoStats(device: 'sda', reads: 10, writes: 5, readBytes: 0, writeBytes: 0, ioMs: 0)
		]);
		disk:applySnapshot(snap: DiskSnapshot(partitions: parts, ioStats: io1, sampledAtMs: 2000));
		local [DiskVolumeRow] is vols: disk:volumes():current();
		Assert:areEqualInt(1, vols:length());
		local DiskVolumeRow is v0: vols:get(index: 0, default: DiskVolumeRow());
		Assert:areEqualString('/', v0:mount);
		Assert:areEqualString('/dev/nvme0n1p2 · ext4', v0:subtitle);
		Assert:areEqualString('50.0 GB / 100.0 GB · 50.0 GB free', v0:usageText);
		Assert:isTrue(v0:hasIo);
		Assert:areEqualString('nvme0n1', v0:ioDevice);
		Assert:areEqualString('R 10.0 MB/s · W 5.0 MB/s · 30 IOPS', v0:ioRatesText);
		local [DiskIoRow] is other: disk:unmatchedIo():current();
		Assert:areEqualInt(1, other:length());
		Assert:areEqualString('sda', other:get(index: 0, default: DiskIoRow()):device);
		Assert:isTrue(disk:hasUnmatchedIo():current());
		Assert:areEqualString('1 volume · 50.0 GB / 100.0 GB · R 10.0 MB/s · W 5.0 MB/s', disk:summary():current());
	}

	Function is testLiveDiskListPartitions(){
		local Disk is disk: ();
		if { disk:supportsPartitions() } then {
			local Array of DiskPartition is parts: disk:listPartitions();
			Assert:isTrue(parts:length() > 0);
			Assert:isTrue(parts:get(index: 0):totalBytes > 0);
		}
	}

	Function is testProcessFilter(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'init', user: 'root', group: 'root'),
			ProcessInfo(pid: 10, ppid: 1, name: 'shell', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 20, ppid: 10, name: 'spectate', user: 'daniel', group: 'daniel')
		]);
		local ProcessCoordinator is proc: (processProvider: FakeProcessProvider(procs: procs, userName: 'daniel', cores: 1));
		local [String] is opts: proc:processFilterOptions():current();
		Assert:areEqualInt(2, opts:length());
		Assert:areEqualString('User Processes', opts:get(index: 0, default: ''));
		Assert:areEqualString('System Processes', opts:get(index: 1, default: ''));
		Assert:areEqualInt(1, proc:processFilterIndex():current());
		Assert:areEqualInt(3, proc:processGridRows():current():length());

		proc:onProcessFilterChange(idx: 0);
		Assert:areEqualInt(0, proc:processFilterIndex():current());
		Assert:areEqualInt(2, proc:processGridRows():current():length());
		Assert:areEqualInt(1, proc:processTreeRoots():current():length());
		Assert:areEqualString('2 · 0.0% CPU · 0.0 GB', proc:processSummary():current());

		proc:onProcessFilterChange(idx: 1);
		Assert:areEqualInt(3, proc:processGridRows():current():length());
		Assert:areEqualString('3 · 0.0% CPU · 0.0 GB', proc:processSummary():current());

		proc:onProcessFilterChange(idx: 99);
		Assert:areEqualInt(1, proc:processFilterIndex():current());
	}

	## Verifies direct [IProcessCoordinator] action capabilities, intents, and [FormatUtil] edge cases.
	Function is testProcessActionIntentsAndFormatEdgeCases(){
		local FakeProcessProvider is prov: (
			procs: Array([
				ProcessInfo(pid: 42, ppid: 1, name: 'worker', user: 'alice', group: 'alice')
			]),
			myPid: 999,
			userName: 'alice',
			supportedMask: ProcessAction:PAUSE:value() | ProcessAction:KILL:value()
		);
		local ProcessCoordinator is proc: (processProvider: prov);
		Assert:isTrue(proc:canPause());
		Assert:isTrue(proc:canKill());
		Assert:isFalse(proc:canReload());
		Assert:isFalse(proc:canTerminate());

		proc:onGridKeySelect(key: '42');
		proc:pauseSelected();
		Assert:isTrue(proc:confirmVisible():current());
		Assert:areEqualString('Pause', proc:confirmActionLabel():current());
		proc:confirmPendingAction();
		Assert:areEqualInt(42, prov:lastActionPid);
		Assert:isTrue(prov:lastAction == ProcessAction:PAUSE);

		Assert:areEqualString('0.0', FormatUtil:formatTenths(tenths: -5));
		Assert:areEqualString('512 KB', FormatUtil:formatMemoryKb(kb: 512));
		Assert:areEqualInt(-1, FormatUtil:parsePositiveInt(raw: '0'));
		Assert:areEqualInt(-1, FormatUtil:parsePositiveInt(raw: 'abc'));
		Assert:areEqualInt(45, FormatUtil:parsePositiveInt(raw: ' 45 '));
	}
}

## In-memory fake implementing both [IShellSettingsStore] and [IActivitySettingsStore] for headless tests.
Class of IShellSettingsStore, IActivitySettingsStore is FakeSettingsStore{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['specLangSpectate', 'coordinator', 'interfaces', [IActivitySettingsStore, IShellSettingsStore]]
	];

	ThemePreset is preset: ThemePreset:LIGHT;
	ThemePreset is savedPreset: ThemePreset:LIGHT;
	Int is refreshMs: 1000;
	Int is savedRefreshMs: 1000;
	Int is windowSec: 30;
	Int is savedWindowSec: 30;
	Boolean is showCoreBars: false;
	Boolean is savedShowCoreBars: false;
	Int is selectedTab: 0;
	Int is savedSelectedTab: 0;
	Boolean is showCpuTemp: false;
	Boolean is savedShowCpuTemp: false;
	Boolean is tempUnitF: false;
	Boolean is savedTempUnitF: false;

	replace Function of ThemePreset is loadThemePreset(){ preset }

	replace Function is saveThemePreset(ThemePreset is preset){
		savedPreset: preset;
	}

	replace Function of Int is loadRefreshRateMs(){ refreshMs }

	replace Function is saveRefreshRateMs(Int is ms){ savedRefreshMs: ms; }

	replace Function of Int is loadChartWindowSec(){ windowSec }

	replace Function is saveChartWindowSec(Int is seconds){ savedWindowSec: seconds; }

	replace Function of Boolean is loadShowCoreBars(){ showCoreBars }

	replace Function is saveShowCoreBars(Boolean is shown){ savedShowCoreBars: shown; }

	replace Function of Int is loadSelectedTab(){ selectedTab }

	replace Function is saveSelectedTab(Int is index){ savedSelectedTab: index; }

	replace Function of Boolean is loadShowCpuTemp(){ showCpuTemp }

	replace Function is saveShowCpuTemp(Boolean is shown){ savedShowCpuTemp: shown; }

	replace Function of Boolean is loadTempUnitF(){ tempUnitF }

	replace Function is saveTempUnitF(Boolean is useF){ savedTempUnitF: useF; }
}

Class of ICpuTempProvider is FakeCpuTempProvider{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['specLangSpectate', 'coordinator', 'interfaces', ICpuTempProvider]
	];

	Float is tempC: 50.0;

	replace Function of Float is sampleC(){ tempC }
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
	Int is myPid: 9999;
	Int is cores: 1;
	String is userName: '';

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

	replace Function of Int is selfPid(){ myPid }

	replace Function of Int is threadCount(){ cores }

	replace Function of String is currentUser(){ userName }
}

Class of IDiskProvider is FakeDiskProvider{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [DiskIoStats, DiskPartition]],
		['specLangSpectate', 'coordinator', 'interfaces', IDiskProvider]
	];

	Array of DiskPartition is partitions: Array();
	Array of DiskIoStats is ioStats: Array();
	Boolean is hasIo: true;

	replace Function of Boolean is supportsIo(){ hasIo }

	replace Function of Array of DiskPartition is listPartitions(){ partitions }

	replace Function of Array of DiskIoStats is listDiskIo(){ ioStats }
}

Class of ICoreCpuProvider is FakeCoreCpuProvider{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['specLangSpectate', 'coordinator', 'interfaces', ICoreCpuProvider],
		['specLangSpectate', 'model', CoreCpuSnapshot]
	];

	CoreCpuSnapshot is snap: ();

	replace Function of CoreCpuSnapshot is sample(){ snap }
}

Class of IMemoryProvider is FakeMemoryProvider{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['base', 'sys', MemoryStats],
		['specLangSpectate', 'coordinator', 'interfaces', IMemoryProvider]
	];

	MemoryStats is snap: ();

	replace Function of MemoryStats is sample(){ snap }
}

Class of IGpuProvider is FakeGpuProvider{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['base', 'sys', GpuStats],
		['specLangSpectate', 'coordinator', 'interfaces', IGpuProvider]
	];

	GpuStats is snap: ();

	replace Function of GpuStats is sample(){ snap }
}
