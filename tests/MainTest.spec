#! specunit: suite
#! Headless unit tests for all Spectate coordinators, adapters, models, and utilities.

## Headless test suite exercising Spectate coordinators and View adapters through fake outbound ports.
Class of SpecUnitTest is MainTest{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['base', 'chart', ChartSeries],
		['base', 'data', [JsonMapOptions, JsonMapper]],
		['base', 'fabric', ThemePreset],
		['base', 'signal', ListEmitter],
		['base', 'struct', Array],
		['base', 'sys', [DiskIoStats, DiskPartition, GpuStats, HardwareInfo, HostStatus, MemoryStats, NetInterfaceStats, ProcessAction, ProcessInfo]],
		['base', 'wardrobe', [ToastKind, TreeNode]],
		['specunit', [SpecUnitTest, TestScope, as Assert()]],
		['specLangSpectate', 'adapter', [ChartUiAdapter, ProcessUiAdapter, ThemeMapper]],
		['specLangSpectate', 'coordinator', [
			ActivityCoordinator, DiskCoordinator, MiniMonitorCoordinator, MiniMonitorManager,
			NetMiniMonitorCoordinator, ProcessCoordinator, ShellCoordinator, ShortcutRouter, SystemNetworkCoordinator
		]],
		['specLangSpectate', 'model', [
			AppSettingsDoc, AppTheme, ChartSeriesData, ChartSeriesRole, CoreCpuSnapshot, DiskIoRow,
			DiskSnapshot, DiskVolumeRow, MiniProcessCardRow, NetInterfaceRow, NetworkSnapshot,
			NoticeKind, ProcessDetailSnapshot, ProcessGridRow, ProcessSnapshot, ProcessTreeRow
		]],
		['specLangSpectate', 'util', [CpuLoadLevel, FormatUtil, ProcessTreeBuilder]]
	];

	replace [Str] is testGroup: ['specLangSpectate'];
	replace TestScope is testScope: TestScope:SURFACE;

	Function is testCoordinatorTabs(){
		local ShellCoordinator is shell: (store: FakeSettingsStore(), icons: FakeIcons());
		local [String] is titles: shell:tabTitles:current();
		Assert:areEqualInt(5, titles:length());
		Assert:areEqualString('Process Tree', titles:get(index: 0, default: ''));
		Assert:areEqualString('Process Grid', titles:get(index: 1, default: ''));
		Assert:areEqualString('Activity Monitor', titles:get(index: 2, default: ''));
		Assert:areEqualString('Disk Status', titles:get(index: 3, default: ''));
		Assert:areEqualString('System & Network', titles:get(index: 4, default: ''));
		Assert:areEqualInt(2, shell:selectedTab:current());
		Assert:isTrue(shell:shortcutHint:current():contains(needle: 'Swap'));
		shell:onTabChange(idx: 0);
		Assert:areEqualInt(0, shell:selectedTab:current());
		Assert:isTrue(shell:shortcutHint:current():contains(needle: 'Terminate'));
		shell:onTabChange(idx: 4);
		Assert:areEqualInt(4, shell:selectedTab:current());
		Assert:isTrue(shell:shortcutHint:current():contains(needle: 'Theme'));
		shell:onTabChange(idx: 99);
		Assert:areEqualInt(4, shell:selectedTab:current());
		shell:onTabChange(idx: -1);
		Assert:areEqualInt(4, shell:selectedTab:current());
	}

	Function is testThemeToggleAndPersist(){
		local FakeSettingsStore is store: (theme: AppTheme:LIGHT);
		local ShellCoordinator is shell: (store: store, icons: FakeIcons());
		Assert:isTrue(shell:theme:current() == AppTheme:LIGHT);
		Assert:areEqualString('Light', shell:themeLabel:current());
		Assert:isTrue(ThemeMapper:toPreset(theme: shell:theme:current()) == ThemePreset:LIGHT);

		shell:toggleTheme();
		Assert:isTrue(shell:theme:current() == AppTheme:DARK);
		Assert:areEqualString('Dark', shell:themeLabel:current());
		Assert:isTrue(store:savedTheme == AppTheme:DARK);
		Assert:isTrue(ThemeMapper:toPreset(theme: shell:theme:current()) == ThemePreset:DARK);

		shell:toggleTheme();
		Assert:isTrue(shell:theme:current() == AppTheme:LIGHT);
		Assert:areEqualString('Light', shell:themeLabel:current());
		Assert:isTrue(store:savedTheme == AppTheme:LIGHT);
	}

	Function is testAboutDialogState(){
		local ShellCoordinator is shell: (store: FakeSettingsStore(), icons: FakeIcons());
		Assert:isFalse(shell:aboutOpen:current());
		shell:openAbout();
		Assert:isTrue(shell:aboutOpen:current());
	}

	Function is testRefreshRateSelection(){
		local ShellCoordinator is shell: (store: FakeSettingsStore(), icons: FakeIcons());
		local [String] is opts: shell:refreshRateOptions:current();
		Assert:areEqualInt(6, opts:length());
		Assert:areEqualString('0.2s', opts:get(index: 0, default: ''));
		Assert:areEqualString('0.5s', opts:get(index: 1, default: ''));
		Assert:areEqualString('10s', opts:get(index: 5, default: ''));
		Assert:areEqualInt(2, shell:refreshRateIndex:current());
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
		local ProcessCoordinator is proc: (
			processProvider: FakeProcessProvider(procs: procs),
			clock: FakeClock(),
			icons: FakeIcons(),
			navigator: FakeNavigator()
		);
		local [ProcessTreeRow] is roots: proc:processTreeRoots:current();
		Assert:areEqualInt(2, roots:length());
		local ProcessTreeRow is initNode: roots:get(index: 0, default: ProcessTreeRow());
		Assert:areEqualString('init', initNode:label());
		Assert:areEqualInt(3, initNode:columns():length());
		Assert:areEqualString('root', initNode:columns():get(index: 0, default: ''));
		Assert:areEqualString('root', initNode:columns():get(index: 1, default: ''));
		Assert:areEqualString('1', initNode:columns():get(index: 2, default: ''));
		Assert:isTrue(initNode:expandable());
		Assert:areEqualInt(1, initNode:children():length());
		local ProcessTreeRow is shellNode: initNode:children():get(index: 0);
		Assert:areEqualString('shell', shellNode:label());
		Assert:areEqualInt(1, shellNode:children():length());
		Assert:areEqualString('spectate', shellNode:children():get(index: 0):label());
		Assert:areEqualString('daniel', shellNode:children():get(index: 0):columns():get(index: 0, default: ''));
		Assert:areEqualString('20', shellNode:children():get(index: 0):columns():get(index: 2, default: ''));
		Assert:areEqualString('orphan', roots:get(index: 1, default: ProcessTreeRow()):label());
		local [ProcessGridRow] is rows: proc:processGridRows:current();
		Assert:areEqualInt(4, rows:length());
		local ProcessGridRow is tr0: rows:get(index: 0, default: ProcessGridRow());
		local [String] is r0: tr0:cells();
		Assert:areEqualInt(7, r0:length());
		Assert:areEqualString('1', r0:get(index: 0, default: ''));
		Assert:areEqualString('init', r0:get(index: 1, default: ''));
		Assert:areEqualString('root', r0:get(index: 2, default: ''));
		Assert:areEqualString('root', r0:get(index: 3, default: ''));
		Assert:areEqualString('0', r0:get(index: 4, default: ''));
		Assert:areEqualString('0.0%', r0:get(index: 5, default: ''));
		Assert:areEqualString('2.5 MB', r0:get(index: 6, default: ''));
		Assert:areEqualString('1', tr0:key());
		Assert:areEqualInt(1, tr0:sortValues():get(index: 0, default: 0.0) as Int);
		Assert:areEqualInt(0, tr0:sortValues():get(index: 4, default: 0.0) as Int);
		Assert:areEqualInt(0, tr0:sortValues():get(index: 5, default: 0.0) as Int);
		Assert:areEqualInt(2560, tr0:sortValues():get(index: 6, default: 0.0) as Int);
	}

	## Verifies self-parent tree safety, confirm auto-cancel on PID exit, and tree toggle/select.
	Function is testProcessTreeSelfParentAndConfirmAutoCancel(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 7, ppid: 7, name: 'self-parent', user: 'alice', group: 'alice'),
			ProcessInfo(pid: 42, ppid: 7, name: 'worker', user: 'alice', group: 'alice')
		]);
		local [ProcessTreeRow] is built: ProcessTreeBuilder:build(procs: procs);
		Assert:areEqualInt(1, built:length());
		Assert:areEqualString('self-parent', built:get(index: 0, default: ProcessTreeRow()):label());
		Assert:areEqualInt(1, built:get(index: 0, default: ProcessTreeRow()):children():length());

		local ProcessCoordinator is proc: (
			processProvider: FakeProcessProvider(procs: procs, myPid: 999, userName: 'alice'),
			clock: FakeClock(),
			icons: FakeIcons(),
			navigator: FakeNavigator()
		);
		proc:onTreeNodeSelect(id: '42');
		Assert:areEqualInt(42, proc:selectedPid:current());
		proc:terminateSelected();
		Assert:isTrue(proc:confirmVisible:current());

		local ProcessSnapshot is nextSnap: (
			procs: Array([ProcessInfo(pid: 7, ppid: 7, name: 'self-parent', user: 'alice', group: 'alice')]),
			cpuUs: Array([0]),
			memKb: Array([1024]),
			sampledAtMs: 2000
		);
		proc:applySnapshot(snap: nextSnap);
		Assert:isFalse(proc:confirmVisible:current());
	}

	Function is testSnapshotRefreshPreservesCollapsed(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'init', user: 'root', group: 'root'),
			ProcessInfo(pid: 10, ppid: 1, name: 'shell', user: 'daniel', group: 'daniel')
		]);
		local ProcessCoordinator is proc: (
			processProvider: FakeProcessProvider(procs: procs, cores: 2),
			clock: FakeClock(),
			icons: FakeIcons(),
			navigator: FakeNavigator()
		);
		local ProcessSnapshot is baseSnap: (
			procs: procs,
			cpuUs: Array([1000000, 100000]),
			memKb: Array([1048576, 524288]),
			sampledAtMs: 1000
		);
		proc:applySnapshot(snap: baseSnap);
		local ProcessTreeRow is first: proc:processTreeRoots:current():get(index: 0, default: ProcessTreeRow());
		Assert:isTrue(first:expanded());
		proc:onTreeNodeToggle(id: first:id(), expanded: false);

		local ProcessSnapshot is snap: (
			procs: procs,
			cpuUs: Array([1500000, 300000]),
			memKb: Array([1048576, 524288]),
			sampledAtMs: 2000
		);
		proc:applySnapshot(snap: snap);
		local ProcessTreeRow is refreshed: proc:processTreeRoots:current():get(index: 0, default: ProcessTreeRow());
		Assert:isFalse(refreshed:expanded());
		local ProcessGridRow is tr0: proc:processGridRows:current():get(index: 0, default: ProcessGridRow());
		Assert:areEqualString('25.0%', tr0:cells():get(index: 5, default: ''));
		Assert:areEqualString('1.0 GB', tr0:cells():get(index: 6, default: ''));
		Assert:areEqualInt(250, tr0:sortValues():get(index: 5, default: 0.0) as Int);
		Assert:areEqualInt(1048576, tr0:sortValues():get(index: 6, default: 0.0) as Int);
		Assert:isTrue(tr0:loadLevel() == CpuLoadLevel:HIGH);
		local ProcessGridRow is tr1: proc:processGridRows:current():get(index: 1, default: ProcessGridRow());
		Assert:areEqualString('10.0%', tr1:cells():get(index: 5, default: ''));
		Assert:areEqualInt(100, tr1:sortValues():get(index: 5, default: 0.0) as Int);
		Assert:areEqualInt(524288, tr1:sortValues():get(index: 6, default: 0.0) as Int);
		Assert:isTrue(tr1:loadLevel() == CpuLoadLevel:MODERATE);
		Assert:areEqualString('2 · 35.0% CPU · 1.5 GB', proc:processSummary:current());
	}

	Function is testCpuTintBands(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'idle', user: 'root', group: 'root'),
			ProcessInfo(pid: 2, ppid: 0, name: 'low', user: 'root', group: 'root'),
			ProcessInfo(pid: 3, ppid: 0, name: 'mod', user: 'root', group: 'root'),
			ProcessInfo(pid: 4, ppid: 0, name: 'high', user: 'root', group: 'root')
		]);
		local ProcessCoordinator is proc: (
			processProvider: FakeProcessProvider(procs: procs, cores: 1),
			clock: FakeClock(),
			icons: FakeIcons(),
			navigator: FakeNavigator()
		);
		proc:applySnapshot(snap: ProcessSnapshot(procs: procs, cpuUs: Array([0, 0, 0, 0]), memKb: Array([0, 0, 0, 0]), sampledAtMs: 1000));
		proc:applySnapshot(snap: ProcessSnapshot(procs: procs, cpuUs: Array([0, 5000, 50000, 250000]), memKb: Array([0, 0, 0, 0]), sampledAtMs: 2000));
		local [ProcessGridRow] is rows: proc:processGridRows:current();
		Assert:isTrue(rows:get(index: 0, default: ProcessGridRow()):loadLevel() == CpuLoadLevel:IDLE);
		Assert:isTrue(rows:get(index: 1, default: ProcessGridRow()):loadLevel() == CpuLoadLevel:LOW);
		Assert:isTrue(rows:get(index: 2, default: ProcessGridRow()):loadLevel() == CpuLoadLevel:MODERATE);
		Assert:isTrue(rows:get(index: 3, default: ProcessGridRow()):loadLevel() == CpuLoadLevel:HIGH);
	}

	Function is testProcessActionsAndConfirmation(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 100, ppid: 1, name: 'worker', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 200, ppid: 1, name: 'spectate', user: 'daniel', group: 'daniel')
		]);
		local FakeProcessProvider is prov: (procs: procs, supportedMask: 2 | 4 | 8, myPid: 200, cores: 1);
		local ProcessCoordinator is proc: (
			processProvider: prov,
			clock: FakeClock(),
			icons: FakeIcons(),
			navigator: FakeNavigator()
		);
		Assert:isTrue(proc:actions():canPause());
		Assert:isTrue(proc:actions():canResume());
		Assert:isTrue(proc:actions():canKill());
		Assert:isFalse(proc:actions():canTerminate());

		proc:killSelected();
		Assert:isFalse(proc:confirmVisible:current());

		proc:onGridKeySelect(key: '100');
		Assert:areEqualInt(100, proc:selectedPid:current());
		proc:pauseSelected();
		Assert:isTrue(proc:confirmVisible:current());
		Assert:areEqualString('Pause process?', proc:confirmTitle:current());
		Assert:areEqualString('Pause', proc:confirmActionLabel:current());
		Assert:isTrue(proc:confirmKind:current() == NoticeKind:WARNING);
		proc:cancelPendingAction();
		Assert:isFalse(proc:confirmVisible:current());
		Assert:areEqualInt(0, prov:lastActionPid);

		proc:killSelected();
		Assert:isTrue(proc:confirmVisible:current());
		Assert:isTrue(proc:confirmKind:current() == NoticeKind:ERROR);
		proc:confirmPendingAction();
		Assert:isFalse(proc:confirmVisible:current());
		Assert:areEqualInt(100, prov:lastActionPid);
		Assert:isTrue(prov:lastAction == ProcessAction:KILL);

		proc:onGridKeySelect(key: '200');
		proc:pauseSelected();
		Assert:isTrue(proc:confirmVisible:current());
		Assert:areEqualString('Pause Spectate?', proc:confirmTitle:current());
		Assert:isTrue(proc:confirmKind:current() == NoticeKind:ERROR);
		Assert:isTrue(proc:confirmMessage:current():contains(needle: 'Spectate itself'));
		proc:cancelPendingAction();

		proc:applySnapshot(snap: ProcessSnapshot(procs: Array([procs:get(index: 0)]), cpuUs: Array([0]), memKb: Array([0]), sampledAtMs: 5000));
		Assert:areEqualInt(-1, proc:selectedPid:current());
	}

	Function is testSearchFilterWithLevenshtein(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'systemd', user: 'root', group: 'root'),
			ProcessInfo(pid: 42, ppid: 1, name: 'spectate', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 99, ppid: 1, name: 'firefox-esr', user: 'daniel', group: 'daniel')
		]);
		local ProcessCoordinator is proc: (
			processProvider: FakeProcessProvider(procs: procs, cores: 1),
			clock: FakeClock(),
			icons: FakeIcons(),
			navigator: FakeNavigator()
		);
		Assert:areEqualInt(3, proc:processGridRows:current():length());

		proc:onSearchQueryChange(query: 'SPEC');
		Assert:areEqualInt(1, proc:processGridRows:current():length());
		Assert:areEqualString('spectate', proc:processGridRows:current():get(index: 0, default: ProcessGridRow()):cells():get(index: 1, default: ''));
		Assert:areEqualString('3 · 0.0% CPU · 0.0 GB', proc:processSummary:current());

		proc:onSearchQueryChange(query: 'spctat');
		Assert:areEqualInt(1, proc:processGridRows:current():length());
		Assert:areEqualString('spectate', proc:processGridRows:current():get(index: 0, default: ProcessGridRow()):cells():get(index: 1, default: ''));

		proc:onSearchQueryChange(query: 'firfx');
		Assert:areEqualInt(1, proc:processGridRows:current():length());
		Assert:areEqualString('firefox-esr', proc:processGridRows:current():get(index: 0, default: ProcessGridRow()):cells():get(index: 1, default: ''));

		proc:onSearchQueryChange(query: '42');
		Assert:areEqualInt(1, proc:processGridRows:current():length());
		Assert:areEqualString('42', proc:processGridRows:current():get(index: 0, default: ProcessGridRow()):key());

		proc:onSearchQueryChange(query: '');
		Assert:areEqualInt(3, proc:processGridRows:current():length());
	}

	Function is testActivityWindowPopoverAndCoreBars(){
		local ActivityCoordinator is act: (
			coreCpuProvider: FakeCoreCpuProvider(),
			memoryProvider: FakeMemoryProvider(),
			gpuProvider: FakeGpuProvider(),
			cpuTempProvider: FakeCpuTempProvider(tempC: 60.0),
			cpuFreqProvider: FakeCpuFreqProvider(mhz: 3450),
			settingsStore: FakeSettingsStore(),
			hardwareProvider: FakeHardwareProvider(),
			icons: FakeIcons(),
			refreshMs: 1000
		);
		Assert:areEqualString('30s', act:cpuWindowLabel:current());
		Assert:isFalse(act:cpuPopoverOpen:current());
		Assert:isFalse(act:showCoreBars:current());
		act:toggleWindowPopover();
		Assert:isTrue(act:cpuPopoverOpen:current());
		act:applyWindowSeconds(raw: '12');
		Assert:isFalse(act:cpuPopoverOpen:current());
		Assert:areEqualString('12s', act:cpuWindowLabel:current());
		act:toggleCoreBars();
		Assert:isTrue(act:showCoreBars:current());
		act:applySnapshot(snap: CoreCpuSnapshot(coreTotals: Array([1000, 1000]), coreIdles: Array([800, 500]), sampledAtMs: 1000));
		act:applySnapshot(snap: CoreCpuSnapshot(coreTotals: Array([2000, 2000]), coreIdles: Array([1300, 1000]), sampledAtMs: 2000));
		Assert:areEqualInt(2, act:cpuSeries:current():length());
		Assert:areEqualInt(2, act:cpuCoreBars:current():length());
	}

	Function is testMemoryAndGpuSeries(){
		local ActivityCoordinator is act: (
			coreCpuProvider: FakeCoreCpuProvider(),
			memoryProvider: FakeMemoryProvider(),
			gpuProvider: FakeGpuProvider(),
			cpuTempProvider: FakeCpuTempProvider(tempC: 60.0),
			cpuFreqProvider: FakeCpuFreqProvider(mhz: 3450),
			settingsStore: FakeSettingsStore(),
			hardwareProvider: FakeHardwareProvider(),
			icons: FakeIcons(),
			refreshMs: 1000
		);
		Assert:areEqualInt(0, act:gpuUsageSeries:current():length());
		Assert:areEqualInt(0, act:gpuMemorySeries:current():length());
		act:applyMemorySnapshot(snap: MemoryStats(totalKb: 10000, freeKb: 4000, availableKb: 6000, buffersKb: 1000, cachedKb: 2000));
		Assert:areEqualInt(3, act:memorySeries:current():length());
		act:applyGpuSnapshot(snap: GpuStats(present: true, usagePct: 42.0, vramUsedBytes: 1024, vramTotalBytes: 4096, tempC: 54.0, clockMhz: 1800));
		Assert:areEqualInt(1, act:gpuUsageSeries:current():length());
		Assert:areEqualInt(1, act:gpuMemorySeries:current():length());
		Assert:areEqualString('54.0°C', act:gpuTempLabel:current());
		Assert:areEqualString('1.80 GHz', act:gpuFreqLabel:current());
	}

	Function is testCpuTempToggleAndUnit(){
		local FakeSettingsStore is st: ();
		local ActivityCoordinator is act: (
			coreCpuProvider: FakeCoreCpuProvider(),
			memoryProvider: FakeMemoryProvider(),
			gpuProvider: FakeGpuProvider(),
			cpuTempProvider: FakeCpuTempProvider(tempC: 62.0),
			cpuFreqProvider: FakeCpuFreqProvider(mhz: 3450),
			settingsStore: st,
			hardwareProvider: FakeHardwareProvider(),
			icons: FakeIcons(),
			refreshMs: 1000
		);
		Assert:isFalse(act:showCpuTemp:current());
		Assert:areEqualString('62.0°C', act:cpuTempLabel:current());
		Assert:areEqualString('3.45 GHz', act:cpuFreqLabel:current());
		act:applyCpuFreqSnapshot(mhz: -1);
		Assert:areEqualString('Temperature', act:cpuFreqLabel:current());
		act:toggleCpuTemp();
		Assert:isTrue(act:showCpuTemp:current());
		Assert:isTrue(st:savedShowCpuTemp);
		act:toggleTempUnit();
		Assert:isTrue(st:savedTempUnitF);
		Assert:areEqualString('143.6°F', act:cpuTempLabel:current());
	}

	Function is testShellSettingsPersistenceAndHardwareTitles(){
		local FakeSettingsStore is st: (theme: AppTheme:DARK, refreshMs: 200, selectedTab: 2, windowSec: 45, showCoreBars: true);
		local ShellCoordinator is shell: (store: st, icons: FakeIcons());
		Assert:isTrue(shell:theme:current() == AppTheme:DARK);
		Assert:areEqualInt(200, shell:refreshRateMs());
		Assert:areEqualInt(2, shell:selectedTab:current());
		shell:onTabChange(idx: 3);
		Assert:areEqualInt(3, st:savedSelectedTab);
		shell:onRefreshRateChange(idx: 1);
		Assert:areEqualInt(500, st:savedRefreshMs);

		local ActivityCoordinator is act: (
			coreCpuProvider: FakeCoreCpuProvider(),
			memoryProvider: FakeMemoryProvider(),
			gpuProvider: FakeGpuProvider(),
			cpuTempProvider: FakeCpuTempProvider(tempC: 55.0),
			cpuFreqProvider: FakeCpuFreqProvider(mhz: 2800),
			settingsStore: st,
			hardwareProvider: FakeHardwareProvider(info: HardwareInfo(cpuModel: 'TestCPU', gpuModel: 'TestGPU', osName: 'TestOS 1.0')),
			icons: FakeIcons(),
			refreshMs: 1000
		);
		Assert:areEqualString('45s', act:cpuWindowLabel:current());
		Assert:isTrue(act:showCoreBars:current());
		Assert:areEqualString('TestOS 1.0', act:cpuSummary:current());
		Assert:areEqualString('TestGPU', act:gpuTitle:current());
		Assert:areEqualString('GPU Usage', act:gpuUsageTitle:current());
	}

	Function is testDiskSnapshotGroupingAndDeltas(){
		local Array of DiskPartition is parts: Array([
			DiskPartition(device: '/dev/nvme0n1p2', mount: '/', fsType: 'ext4', totalBytes: 107374182400, usedBytes: 53687091200, availBytes: 53687091200)
		]);
		local FakeDiskProvider is diskProv: (partitions: parts, hasIo: true);
		local DiskCoordinator is disk: (diskProvider: diskProv, clock: FakeClock());
		local Array of DiskIoStats is io0: Array([
			DiskIoStats(device: 'nvme0n1', reads: 100, writes: 50, readBytes: 0, writeBytes: 0, ioMs: 1000),
			DiskIoStats(device: 'sda', reads: 10, writes: 5, readBytes: 0, writeBytes: 0, ioMs: 0)
		]);
		disk:applySnapshot(snap: DiskSnapshot(partitions: parts, ioStats: io0, sampledAtMs: 1000));
		local Array of DiskIoStats is io1: Array([
			DiskIoStats(device: 'nvme0n1', reads: 120, writes: 60, readBytes: 10485760, writeBytes: 5242880, ioMs: 1250),
			DiskIoStats(device: 'sda', reads: 10, writes: 5, readBytes: 0, writeBytes: 0, ioMs: 0)
		]);
		disk:applySnapshot(snap: DiskSnapshot(partitions: parts, ioStats: io1, sampledAtMs: 2000));
		local [DiskVolumeRow] is vols: disk:volumes:current();
		Assert:areEqualInt(1, vols:length());
		local DiskVolumeRow is v0: vols:get(index: 0, default: DiskVolumeRow());
		Assert:areEqualString('/', v0:mount());
		Assert:areEqualString('/dev/nvme0n1p2 · ext4', v0:subtitle:current());
		Assert:areEqualString('50.0 GB / 100.0 GB · 50.0 GB free', v0:usageText:current());
		Assert:isTrue(v0:hasIo:current());
		Assert:areEqualString('nvme0n1', v0:ioDevice:current());
		Assert:areEqualString('R 10.0 MB/s · W 5.0 MB/s · 30 IOPS', v0:ioRatesText:current());
		local [DiskIoRow] is other: disk:unmatchedIo:current();
		Assert:areEqualInt(1, other:length());
		Assert:areEqualString('sda', other:get(index: 0, default: DiskIoRow()):device());
		Assert:isTrue(disk:hasUnmatchedIo:current());
		Assert:areEqualString('1 volume · 50.0 GB / 100.0 GB · R 10.0 MB/s · W 5.0 MB/s', disk:summary:current());
	}

	## Verifies DiskCoordinator without I/O support, counter-wrap clamping, and pluralization.
	Function is testDiskCoordinatorNoIoAndCounterWrap(){
		local Int is gb: 1073741824;
		local Array of DiskPartition is twoParts: Array([
			DiskPartition(device: '/dev/sda1', mount: '/', fsType: 'ext4', totalBytes: 100 * gb, usedBytes: 25 * gb, availBytes: 75 * gb),
			DiskPartition(device: '/dev/sdb1', mount: '/data', fsType: 'xfs', totalBytes: 200 * gb, usedBytes: 50 * gb, availBytes: 150 * gb)
		]);
		local DiskCoordinator is noIo: (diskProvider: FakeDiskProvider(hasIo: false, partitions: twoParts), clock: FakeClock());
		Assert:isFalse(noIo:hasUnmatchedIo:current());
		Assert:areEqualInt(2, noIo:volumes:current():length());
		Assert:isFalse(noIo:volumes:current():get(index: 0, default: DiskVolumeRow()):hasIo:current());
		Assert:isTrue(noIo:summary:current():startsWith(prefix: '2 volumes'));

		local DiskCoordinator is wrapDisk: (diskProvider: FakeDiskProvider(hasIo: true, partitions: twoParts), clock: FakeClock());
		wrapDisk:applySnapshot(snap: DiskSnapshot(
			partitions: twoParts,
			ioStats: Array([DiskIoStats(device: 'sda', reads: 100, writes: 50, readBytes: 50 * 1048576, writeBytes: 20 * 1048576, ioMs: 500)]),
			sampledAtMs: 1000
		));
		wrapDisk:applySnapshot(snap: DiskSnapshot(
			partitions: twoParts,
			ioStats: Array([DiskIoStats(device: 'sda', reads: 10, writes: 5, readBytes: 10 * 1048576, writeBytes: 5 * 1048576, ioMs: 5000)]),
			sampledAtMs: 2000
		));
		local DiskVolumeRow is v0: wrapDisk:volumes:current():get(index: 0, default: DiskVolumeRow());
		Assert:isTrue(v0:hasIo:current());
		Assert:areEqualString('R 0.0 MB/s · W 0.0 MB/s · 0 IOPS', v0:ioRatesText:current());
		Assert:isTrue(v0:ioActivityRatio:current() <= 1.0);
	}

	Function is testProcessFilter(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'init', user: 'root', group: 'root'),
			ProcessInfo(pid: 10, ppid: 1, name: 'shell', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 20, ppid: 10, name: 'spectate', user: 'daniel', group: 'daniel')
		]);
		local ProcessCoordinator is proc: (
			processProvider: FakeProcessProvider(procs: procs, userName: 'daniel', cores: 1),
			clock: FakeClock(),
			icons: FakeIcons(),
			navigator: FakeNavigator()
		);
		local [String] is opts: proc:processFilterOptions:current();
		Assert:areEqualInt(2, opts:length());
		Assert:areEqualString('User Processes', opts:get(index: 0, default: ''));
		Assert:areEqualString('System Processes', opts:get(index: 1, default: ''));
		Assert:areEqualInt(1, proc:processFilterIndex:current());
		Assert:areEqualInt(3, proc:processGridRows:current():length());

		proc:onProcessFilterChange(idx: 0);
		Assert:areEqualInt(0, proc:processFilterIndex:current());
		Assert:areEqualInt(2, proc:processGridRows:current():length());
		Assert:areEqualInt(1, proc:processTreeRoots:current():length());
		Assert:areEqualString('2 · 0.0% CPU · 0.0 GB', proc:processSummary:current());

		proc:onProcessFilterChange(idx: 1);
		Assert:areEqualInt(3, proc:processGridRows:current():length());
		Assert:areEqualString('3 · 0.0% CPU · 0.0 GB', proc:processSummary:current());

		proc:onProcessFilterChange(idx: 99);
		Assert:areEqualInt(1, proc:processFilterIndex:current());
	}

	## Verifies direct [IProcessCoordinator] action capabilities, intents, and strict [FormatUtil] parsing.
	Function is testProcessActionIntentsAndFormatEdgeCases(){
		local FakeProcessProvider is prov: (
			procs: Array([
				ProcessInfo(pid: 42, ppid: 1, name: 'worker', user: 'alice', group: 'alice')
			]),
			myPid: 999,
			userName: 'alice',
			supportedMask: ProcessAction:PAUSE:value() | ProcessAction:KILL:value()
		);
		local ProcessCoordinator is proc: (
			processProvider: prov,
			clock: FakeClock(),
			icons: FakeIcons(),
			navigator: FakeNavigator()
		);
		Assert:isTrue(proc:actions():canPause());
		Assert:isTrue(proc:actions():canKill());
		Assert:isFalse(proc:actions():canReload());
		Assert:isFalse(proc:actions():canTerminate());

		proc:onGridKeySelect(key: '42');
		proc:pauseSelected();
		Assert:isTrue(proc:confirmVisible:current());
		Assert:areEqualString('Pause', proc:confirmActionLabel:current());
		proc:confirmPendingAction();
		Assert:areEqualInt(42, prov:lastActionPid);
		Assert:isTrue(prov:lastAction == ProcessAction:PAUSE);

		Assert:areEqualString('0.0', FormatUtil:formatTenths(tenths: -5));
		Assert:areEqualString('512 KB', FormatUtil:formatMemoryKb(kb: 512));
		Assert:areEqualString('1.5 MB', FormatUtil:formatMemoryKb(kb: 1536));
		Assert:areEqualString('1.0 GB', FormatUtil:formatMemoryKb(kb: 1048576));
		Assert:areEqualString('2.0 GB', FormatUtil:formatMemoryKb(kb: 2122137));
		Assert:areEqualInt(-1, FormatUtil:parsePositiveInt(raw: '0'));
		Assert:areEqualInt(-1, FormatUtil:parsePositiveInt(raw: 'abc'));
		Assert:areEqualInt(-1, FormatUtil:parsePositiveInt(raw: '12abc'));
		Assert:areEqualInt(45, FormatUtil:parsePositiveInt(raw: ' 45 '));
		Assert:areEqualInt(-7, FormatUtil:parseInt(s: '-7'));
		Assert:areEqualInt(99, FormatUtil:parseInt(s: '7x', default: 99));
		Assert:areEqualInt(5, FormatUtil:parseUInt(s: '5', default: 99));
		Assert:areEqualInt(99, FormatUtil:parseUInt(s: '-5', default: 99));
		Assert:areEqualInt(-1, FormatUtil:parsePid(raw: '0'));
		Assert:areEqualInt(123, FormatUtil:parsePid(raw: '123'));
		Assert:areEqualString('1 volume', "1 {{FormatUtil:pluralize(count: 1, singular: 'volume', plural: 'volumes')}}");
		Assert:areEqualString('2 volumes', "2 {{FormatUtil:pluralize(count: 2, singular: 'volume', plural: 'volumes')}}");
		Assert:areEqualString('1.5 GB', FormatUtil:formatGbFromMb(mb: 1536));
		Assert:areEqualString('8 GB', FormatUtil:formatGbCompactFromKb(kb: 8 * 1048576));
		Assert:areEqualString('1.5 GB', FormatUtil:formatGbCompactFromKb(kb: 1572864));
		Assert:areEqualString('2d 1h 5m', FormatUtil:formatUptime(seconds: 2 * 86400 + 3600 + 300));
	}

	## Verifies Swap arc gauge percentage, fraction labels, and persistence in [ActivityCoordinator].
	Function is testSwapGaugeAndPersistence(){
		local FakeSettingsStore is store: (showSwap: false);
		local ActivityCoordinator is act: (
			coreCpuProvider: FakeCoreCpuProvider(),
			memoryProvider: FakeMemoryProvider(),
			gpuProvider: FakeGpuProvider(),
			cpuTempProvider: FakeCpuTempProvider(),
			cpuFreqProvider: FakeCpuFreqProvider(),
			settingsStore: store,
			hardwareProvider: FakeHardwareProvider(),
			icons: FakeIcons()
		);
		Assert:isFalse(act:showSwap:current());
		act:toggleSwap();
		Assert:isTrue(act:showSwap:current());
		Assert:isTrue(store:savedShowSwap);

		act:applyMemorySnapshot(snap: MemoryStats(
			totalKb: 16 * 1048576, freeKb: 8 * 1048576, availableKb: 10 * 1048576,
			buffersKb: 1048576, cachedKb: 1048576,
			swapTotalKb: 8 * 1048576, swapFreeKb: 6815744
		));
		Assert:areEqualString('1.5 GB', act:swapUsedLabel:current());
		Assert:areEqualString('8 GB', act:swapTotalLabel:current());
		Assert:isTrue(act:swapUsedPct:current() > 18.0 && act:swapUsedPct:current() < 19.5);

		act:applyMemorySnapshot(snap: MemoryStats(
			totalKb: 16 * 1048576, freeKb: 8 * 1048576, availableKb: 10 * 1048576,
			buffersKb: 0, cachedKb: 0, swapTotalKb: 0, swapFreeKb: 0
		));
		Assert:areEqualString('0.0 GB', act:swapUsedLabel:current());
		Assert:areEqualString('0 GB', act:swapTotalLabel:current());
	}

	## Verifies [SystemNetworkCoordinator] host metadata, uptime/load, unstacked RX/TX rates, and wrap safety.
	Function is testSystemNetworkCoordinatorHostAndRates(){
		local FakeSystemNetworkProvider is prov: (
			status: HostStatus(uptimeSec: 3665, load1: '0.45', load5: '0.32', load15: '0.28'),
			ifaces: Array([
				NetInterfaceStats(name: 'enp5s0', rxBytes: 10 * 1048576, txBytes: 5 * 1048576, isUp: true, speedMbps: 1000)
			])
		);
		local HardwareInfo is hw: (
			cpuModel: 'AMD Ryzen 9',
			gpuModel: 'Radeon RX',
			osName: 'Kubuntu 24.04',
			hostname: 'workstation',
			kernel: '6.8.0',
			arch: 'x86_64'
		);
		local SystemNetworkCoordinator is sn: (
			provider: prov,
			hardwareProvider: FakeHardwareProvider(info: hw),
			clock: FakeClock(),
			refreshMs: 1000
		);
		Assert:areEqualString('workstation', sn:hostnameLabel:current());
		Assert:areEqualString('Kubuntu 24.04', sn:osLabel:current());
		Assert:areEqualString('6.8.0', sn:kernelLabel:current());
		Assert:areEqualString('x86_64', sn:archLabel:current());
		Assert:areEqualString('AMD Ryzen 9', sn:cpuLabel:current());
		Assert:areEqualString('Radeon RX', sn:gpuLabel:current());
		Assert:areEqualString('1h 1m 5s', sn:uptimeLabel:current());
		Assert:areEqualString('0.45 · 0.32 · 0.28', sn:loadAvgLabel:current());

		sn:applySnapshot(snap: NetworkSnapshot(
			hostStatus: HostStatus(uptimeSec: 3666, load1: '0.50', load5: '0.35', load15: '0.29'),
			interfaces: Array([
				NetInterfaceStats(name: 'enp5s0', rxBytes: 10 * 1048576, txBytes: 5 * 1048576, isUp: true, speedMbps: 1000)
			]),
			sampledAtMs: 1000
		));
		sn:applySnapshot(snap: NetworkSnapshot(
			hostStatus: HostStatus(uptimeSec: 3667, load1: '0.55', load5: '0.36', load15: '0.30'),
			interfaces: Array([
				NetInterfaceStats(name: 'enp5s0', rxBytes: 12 * 1048576, txBytes: 6 * 1048576, isUp: true, speedMbps: 1000)
			]),
			sampledAtMs: 2000
		));
		Assert:areEqualString('Network · RX 2.0 MB/s · TX 1.0 MB/s', sn:networkTitle:current());
		local [ChartSeriesData] is ser: sn:networkSeries:current();
		Assert:areEqualInt(2, ser:length());
		Assert:areEqualString('RX', ser:get(index: 0, default: ChartSeriesData()):name());
		Assert:isTrue(ser:get(index: 0, default: ChartSeriesData()):role() == ChartSeriesRole:NET_RX);
		Assert:areEqualString('TX', ser:get(index: 1, default: ChartSeriesData()):name());
		Assert:isTrue(ser:get(index: 1, default: ChartSeriesData()):role() == ChartSeriesRole:NET_TX);
		Assert:isTrue(sn:networkMaxMb:current() >= 2.0);
		local [NetInterfaceRow] is rows: sn:interfaces:current();
		Assert:areEqualInt(1, rows:length());
		Assert:areEqualString('Up · 1000 Mbps', rows:get(index: 0, default: NetInterfaceRow()):statusText:current());
		Assert:areEqualString('RX 2.0 MB/s · TX 1.0 MB/s', rows:get(index: 0, default: NetInterfaceRow()):ratesText:current());
		Assert:isTrue(sn:footerSummary:current():startsWith(prefix: '1 interface'));
	}

	## Verifies mini-monitor window title, pin/opacity port calls, action dispatch, and close on exit.
	Function is testMiniMonitorCoordinator(){
		local FakeProcessProvider is prov: (cores: 2);
		local FakeMiniWindowPort is winPort: ();
		local MiniMonitorCoordinator is mini: (
			windowKey: 'p:1',
			pid: 1,
			name: 'demo.exe',
			provider: prov,
			clock: FakeClock(),
			icons: FakeIcons(),
			windowPort: winPort,
			user: 'danie',
			group: 'danie',
			ppid: 4
		);
		Assert:areEqualString('demo.exe (1)', mini:windowTitle());
		mini:togglePin();
		Assert:isTrue(winPort:lastPinned);
		Assert:areEqualString('p:1', winPort:lastKey);
		mini:onOpacityChange(pct: 65.0);
		Assert:areEqualInt(65, winPort:lastOpacity);
		mini:killProcess();
		Assert:areEqualInt(1, prov:lastActionPid);
		Assert:isTrue(prov:lastAction == ProcessAction:KILL);
		mini:applySnapshot(snap: ProcessDetailSnapshot(pid: 1, alive: false, sampledAtMs: 2000));
		Assert:areEqualString('p:1', winPort:closedKey);
	}

	## Verifies descendant badges, purity of `descendantCounts`, and iterative subtree helpers.
	Function is testProcessTreeDescendantBadgesAndSubtree(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'root', user: 'alice', group: 'staff'),
			ProcessInfo(pid: 10, ppid: 1, name: 'childA', user: 'alice', group: 'staff'),
			ProcessInfo(pid: 11, ppid: 1, name: 'childB', user: 'alice', group: 'staff'),
			ProcessInfo(pid: 20, ppid: 10, name: 'grandchild', user: 'alice', group: 'staff')
		]);
		local [Int: Array of Int] is children: ();
		children:set(key: 1, value: Array([10, 11]));
		children:set(key: 10, value: Array([20]));
		local [Int: Int] is counts: ProcessTreeBuilder:descendantCounts(childrenByPpid: children, allPids: [1, 10, 11, 20]);
		Assert:areEqualInt(3, counts:get(key: 1, default: 0));
		Assert:areEqualInt(1, counts:get(key: 10, default: 0));
		Assert:areEqualInt(0, counts:get(key: 11, default: 0));
		local [ProcessTreeRow] is roots: ProcessTreeBuilder:build(procs: procs);
		Assert:areEqualInt(1, roots:length());
		local ProcessTreeRow is root: roots:get(index: 0, default: ProcessTreeRow());
		Assert:areEqualString('3', root:badgeText());
		Assert:isTrue(root:badgeClickable());
		local ProcessTreeRow is childA: root:children():get(index: 0, default: ProcessTreeRow());
		Assert:areEqualString('1', childA:badgeText());
		Assert:isTrue(childA:badgeClickable());
		local ProcessTreeRow is childB: root:children():get(index: 1, default: ProcessTreeRow());
		Assert:areEqualString('', childB:badgeText());
		Assert:isFalse(childB:badgeClickable());
		Assert:areEqualInt(2, ProcessTreeBuilder:countDirectChildren(procs: procs, pid: 1));
		Assert:areEqualInt(4, ProcessTreeBuilder:collectSubtreePids(procs: procs, rootPid: 1):length());
		Assert:areEqualInt(2, ProcessTreeBuilder:collectSubtreePids(procs: procs, rootPid: 10):length());
		local ProcessCoordinator is proc: (
			processProvider: FakeProcessProvider(procs: procs),
			clock: FakeClock(),
			icons: FakeIcons(),
			navigator: FakeNavigator()
		);
		local [ProcessGridRow] is gRows: proc:processGridRows:current();
		Assert:areEqualString('3', gRows:get(index: 0, default: ProcessGridRow()):badgeText());
		Assert:isTrue(gRows:get(index: 0, default: ProcessGridRow()):badgeClickable());
		Assert:areEqualString('1', gRows:get(index: 1, default: ProcessGridRow()):badgeText());
		Assert:areEqualString('', gRows:get(index: 2, default: ProcessGridRow()):badgeText());
	}

	## Verifies group mini-monitor cards, pre-bound `onSelect` callbacks, and exit fallback.
	Function is testMiniMonitorGroupModeAndCardSelection(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'parent', user: 'alice', group: 'staff'),
			ProcessInfo(pid: 12, ppid: 1, name: 'workerB', user: 'alice', group: 'staff'),
			ProcessInfo(pid: 5, ppid: 1, name: 'workerA', user: 'alice', group: 'staff')
		]);
		local FakeProcessProvider is prov: (procs: procs);
		local MiniMonitorCoordinator is mini: (
			windowKey: 'g:1',
			pid: 1,
			name: 'parent',
			provider: prov,
			clock: FakeClock(),
			icons: FakeIcons(),
			windowPort: FakeMiniWindowPort(),
			user: 'alice',
			group: 'staff',
			ppid: 0,
			includeChildren: true
		);
		Assert:areEqualString('parent (1, +2)', mini:windowTitle());
		local [MiniProcessCardRow] is cards: mini:detailCards:current();
		Assert:areEqualInt(3, cards:length());
		Assert:areEqualInt(1, cards:get(index: 0, default: MiniProcessCardRow()):pid());
		Assert:isTrue(cards:get(index: 0, default: MiniProcessCardRow()):selected:current());
		Assert:areEqualInt(5, cards:get(index: 1, default: MiniProcessCardRow()):pid());
		Assert:areEqualInt(12, cards:get(index: 2, default: MiniProcessCardRow()):pid());
		Assert:isTrue(cards:get(index: 0, default: MiniProcessCardRow()):line1:current():contains(needle: 'Handles: 42'));
		Assert:isTrue(cards:get(index: 0, default: MiniProcessCardRow()):line2:current():contains(needle: 'Children: 2'));
		Assert:isTrue(cards:get(index: 0, default: MiniProcessCardRow()):line3:current():contains(needle: 'Path:'));
		local Function is selFn: cards:get(index: 1, default: MiniProcessCardRow()):onSelect();
		selFn();
		Assert:isTrue(mini:detailCards:current():get(index: 1, default: MiniProcessCardRow()):selected:current());
		mini:terminateProcess();
		Assert:areEqualInt(5, prov:lastActionPid);
		local ProcessDetailSnapshot is nextRoot: (
			pid: 1, alive: true, name: 'parent', user: 'alice', group: 'staff', isGroup: true,
			children: [ProcessDetailSnapshot(pid: 12, alive: true, name: 'workerB', user: 'alice', group: 'staff', ppid: 1, handles: 10, sampledAtMs: 2000)],
			sampledAtMs: 2000
		);
		mini:applySnapshot(snap: nextRoot);
		mini:pauseProcess();
		Assert:areEqualInt(1, prov:lastActionPid);
	}

	## Verifies [ShellCoordinator] refresh listener notification and invalid persisted setting fallbacks.
	Function is testShellRefreshListenerAndInvalidDefaults(){
		local FakeSettingsStore is store: (selectedTab: 99, refreshMs: 12345);
		local FakeRefreshListener is listener: ();
		local ShellCoordinator is shell: (store: store, icons: FakeIcons());
		shell:addRefreshListener(listener: listener);
		Assert:areEqualInt(2, shell:selectedTab:current());
		Assert:areEqualInt(1000, shell:refreshRateMs());
		shell:onRefreshRateChange(idx: 0);
		Assert:areEqualInt(200, listener:lastMs);
		shell:onRefreshRateChange(idx: 99);
		Assert:areEqualInt(200, listener:lastMs);
	}

	## Verifies [MiniMonitorManager] open, sampling, snapshot apply, refresh fan-out, and unregister.
	Function is testMiniMonitorManagerLifecycle(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 10, ppid: 1, name: 'app', user: 'alice', group: 'staff')
		]);
		local FakeProcessProvider is prov: (procs: procs);
		local FakeClock is clk: ();
		local FakeMiniWindowPort is winPort: ();
		local ActivityCoordinator is act: (
			coreCpuProvider: FakeCoreCpuProvider(), memoryProvider: FakeMemoryProvider(),
			gpuProvider: FakeGpuProvider(), cpuTempProvider: FakeCpuTempProvider(),
			cpuFreqProvider: FakeCpuFreqProvider(), settingsStore: FakeSettingsStore(),
			hardwareProvider: FakeHardwareProvider(), icons: FakeIcons()
		);
		local SystemNetworkCoordinator is sn: (
			provider: FakeSystemNetworkProvider(), hardwareProvider: FakeHardwareProvider(), clock: clk
		);
		local MiniMonitorManager is mgr: (
			procProvider: prov, clock: clk, icons: FakeIcons(), settingsStore: FakeSettingsStore(),
			windowPort: winPort, actCoord: act, sysNetCoord: sn
		);
		mgr:openMiniMonitor(pid: 10, name: 'app', user: 'alice', group: 'staff', ppid: 1);
		Assert:areEqualString('p:10', winPort:openedKey);
		local [ProcessDetailSnapshot] is snaps: mgr:sampleOpen(workerProvider: prov, workerClock: clk);
		Assert:areEqualInt(1, snaps:length());
		mgr:applySnapshots(snaps: snaps);
		mgr:onRefreshMsChanged(ms: 500);
		mgr:unregister(key: 'p:10');
		Assert:areEqualInt(0, mgr:sampleOpen(workerProvider: prov, workerClock: clk):length());
		mgr:openInterfaceMonitor(name: 'enp5s0');
		Assert:areEqualString('n:enp5s0', winPort:openedNetKey);
		mgr:unregister(key: 'n:enp5s0');
	}

	## Verifies [NetMiniMonitorCoordinator] rates, metadata fields, pin, opacity, and chart series.
	Function is testNetMiniMonitorCoordinator(){
		local FakeMiniWindowPort is winPort: ();
		local NetMiniMonitorCoordinator is net: (
			windowKey: 'n:eth0',
			ifaceName: 'eth0',
			icons: FakeIcons(),
			windowPort: winPort
		);
		Assert:areEqualString('eth0', net:windowTitle());
		net:applyStats(
			st: NetInterfaceStats(
				name: 'eth0', rxBytes: 10 * 1048576, txBytes: 4 * 1048576, isUp: true, speedMbps: 1000,
				rxPackets: 100, txPackets: 50, rxErrors: 1, txErrors: 2, rxDrops: 3, txDrops: 4,
				mac: 'aa:bb:cc:dd:ee:ff', ipv4: '192.168.1.10', ipv6: 'fe80::1'
			),
			sampledAtMs: 1000
		);
		net:applyStats(
			st: NetInterfaceStats(
				name: 'eth0', rxBytes: 12 * 1048576, txBytes: 5 * 1048576, isUp: true, speedMbps: 1000,
				rxPackets: 120, txPackets: 60, rxErrors: 1, txErrors: 2, rxDrops: 3, txDrops: 4,
				mac: 'aa:bb:cc:dd:ee:ff', ipv4: '192.168.1.10', ipv6: 'fe80::1'
			),
			sampledAtMs: 2000
		);
		Assert:areEqualString('RX 2.0 MB/s · TX 1.0 MB/s', net:ratesTitle:current());
		Assert:areEqualString('Up', net:statusLabel:current());
		Assert:areEqualString('1000 Mbps', net:speedLabel:current());
		Assert:areEqualString('aa:bb:cc:dd:ee:ff', net:macLabel:current());
		Assert:areEqualString('192.168.1.10', net:ipv4Label:current());
		Assert:areEqualString('fe80::1', net:ipv6Label:current());
		Assert:areEqualString('RX 120 · TX 60', net:packetsLabel:current());
		Assert:areEqualString('Err 1/2 · Drop 3/4', net:errorsDropsLabel:current());
		Assert:areEqualInt(2, net:trafficSeries:current():length());
		net:togglePin();
		Assert:isTrue(winPort:lastPinned);
		Assert:areEqualString('n:eth0', winPort:lastKey);
		net:onOpacityChange(pct: 70.0);
		Assert:areEqualInt(70, winPort:lastOpacity);
	}

	## Verifies [ShortcutRouter] global Ctrl shortcuts and tab-scoped fallback actions.
	Function is testShortcutRouter(){
		local ShellCoordinator is shell: (store: FakeSettingsStore(), icons: FakeIcons());
		local FakeProcessProvider is prov: (procs: Array([
			ProcessInfo(pid: 42, ppid: 1, name: 'worker', user: 'alice', group: 'alice')
		]));
		local ProcessCoordinator is proc: (
			processProvider: prov, clock: FakeClock(), icons: FakeIcons(), navigator: FakeNavigator()
		);
		local ActivityCoordinator is act: (
			coreCpuProvider: FakeCoreCpuProvider(), memoryProvider: FakeMemoryProvider(),
			gpuProvider: FakeGpuProvider(), cpuTempProvider: FakeCpuTempProvider(),
			cpuFreqProvider: FakeCpuFreqProvider(), settingsStore: FakeSettingsStore(),
			hardwareProvider: FakeHardwareProvider(), icons: FakeIcons()
		);
		local ShortcutRouter is router: (shell: shell, proc: proc, activity: act);
		Assert:isTrue(router:handleGlobal(key: 51, mods: 2));
		Assert:areEqualInt(2, shell:selectedTab:current());
		Assert:isFalse(router:handleGlobal(key: 102, mods: 2));
		Assert:isFalse(proc:searchFocused:current());
		Assert:isTrue(router:handleGlobal(key: 98, mods: 2));
		Assert:isTrue(act:showCoreBars:current());
		Assert:isTrue(router:handleGlobal(key: 119, mods: 2));
		Assert:isTrue(act:cpuPopoverOpen:current());
		Assert:isTrue(router:handleFallback(key: 27));
		Assert:isFalse(act:cpuPopoverOpen:current());
		Assert:isTrue(router:handleGlobal(key: 49, mods: 2));
		Assert:areEqualInt(0, shell:selectedTab:current());
		Assert:isTrue(router:handleGlobal(key: 102, mods: 2));
		Assert:isTrue(proc:searchFocused:current());
	}

	## Verifies typed [AppSettingsDoc] serialization and deserialization defaults via [JsonMapper].
	Function is testAppSettingsDocJsonRoundTrip(){
		local AppSettingsDoc is src: ();
		src:theme: 'dark';
		src:refreshRateMs: 500;
		src:chartWindowSec: 60;
		src:showCoreBars: true;
		src:showCpuTemp: true;
		src:tempUnitF: true;
		src:showSwap: true;
		src:selectedTab: 4;
		local String is json: JsonMapper():serialize(source: src);
		local AppSettingsDoc is dst: ();
		JsonMapper():deserializeInto(text: json, target: dst, options: JsonMapOptions(strict: false)) as Void;
		Assert:areEqualString('dark', dst:theme);
		Assert:areEqualInt(500, dst:refreshRateMs);
		Assert:areEqualInt(60, dst:chartWindowSec);
		Assert:isTrue(dst:showCoreBars);
		Assert:isTrue(dst:showCpuTemp);
		Assert:isTrue(dst:tempUnitF);
		Assert:isTrue(dst:showSwap);
		Assert:areEqualInt(4, dst:selectedTab);
	}

	## Verifies [ProcessUiAdapter] and [ChartUiAdapter] map pure coordinator emitters cleanly.
	Function is testViewAdaptersMappingAndDispose(){
		local Array of ProcessInfo is procs: Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'init', user: 'root', group: 'root')
		]);
		local ProcessCoordinator is proc: (
			processProvider: FakeProcessProvider(procs: procs),
			clock: FakeClock(), icons: FakeIcons(), navigator: FakeNavigator()
		);
		local ProcessUiAdapter is procUi: (proc: proc);
		Assert:areEqualInt(1, procUi:treeRoots:current():length());
		Assert:areEqualString('init', procUi:treeRoots:current():get(index: 0, default: TreeNode()):label);
		Assert:areEqualInt(1, procUi:gridRows:current():length());
		Assert:isTrue(procUi:confirmKind:current() == ToastKind:WARNING);
		procUi:onTreeSelect(node: TreeNode(id: '1', label: 'init'));
		Assert:areEqualInt(1, proc:selectedPid:current());
		procUi:dispose();

		local ActivityCoordinator is act: (
			coreCpuProvider: FakeCoreCpuProvider(), memoryProvider: FakeMemoryProvider(),
			gpuProvider: FakeGpuProvider(), cpuTempProvider: FakeCpuTempProvider(),
			cpuFreqProvider: FakeCpuFreqProvider(), settingsStore: FakeSettingsStore(),
			hardwareProvider: FakeHardwareProvider(), icons: FakeIcons()
		);
		local ChartUiAdapter is charts: ();
		local ListEmitter of ChartSeries is mapped: charts:map(source: act:memorySeries, fillAlpha: 77);
		act:applyMemorySnapshot(snap: MemoryStats(totalKb: 10000, freeKb: 4000, availableKb: 6000, buffersKb: 1000, cachedKb: 2000));
		Assert:areEqualInt(3, mapped:current():length());
		charts:dispose();
	}
}

## In-memory fake implementing both [IShellSettingsStore] and [IActivitySettingsStore].
Class of IShellSettingsStore, IActivitySettingsStore is FakeSettingsStore{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['specLangSpectate', 'coordinator', 'interfaces', [IActivitySettingsStore, IShellSettingsStore]],
		['specLangSpectate', 'model', AppTheme]
	];

	AppTheme is theme: AppTheme:LIGHT;
	AppTheme is savedTheme: AppTheme:LIGHT;
	Int is refreshMs: 1000;
	Int is savedRefreshMs: 1000;
	Int is windowSec: 30;
	Int is savedWindowSec: 30;
	Boolean is showCoreBars: false;
	Boolean is savedShowCoreBars: false;
	Int is selectedTab: 2;
	Int is savedSelectedTab: 2;
	Boolean is showCpuTemp: false;
	Boolean is savedShowCpuTemp: false;
	Boolean is tempUnitF: false;
	Boolean is savedTempUnitF: false;
	Boolean is showSwap: false;
	Boolean is savedShowSwap: false;

	replace Function of AppTheme is loadTheme(){ theme }
	replace Function is saveTheme(AppTheme is theme){ savedTheme: theme; }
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
	replace Function of Boolean is loadShowSwap(){ showSwap }
	replace Function is saveShowSwap(Boolean is shown){ savedShowSwap: shown; }
}

Class of IClock is FakeClock{
	replace [String] is namespace: ['specLangSpectate', 'tests'];
	merge [[String]] is using: [['specLangSpectate', 'coordinator', 'interfaces', IClock]];
	Int is nowMs: 1000;
	replace Function of Int is monotonicMs(){ nowMs }
}

Class of IIconProvider is FakeIcons{
	replace [String] is namespace: ['specLangSpectate', 'tests'];
	merge [[String]] is using: [
		['base', 'sys', ProcessAction],
		['specLangSpectate', 'coordinator', 'interfaces', IIconProvider]
	];
	replace Function of String is icon(String is _path){ '' }
	replace Function of String is forProcessAction(ProcessAction is _action){ '' }
}

Class of IHardwareInfoProvider is FakeHardwareProvider{
	replace [String] is namespace: ['specLangSpectate', 'tests'];
	merge [[String]] is using: [
		['base', 'sys', HardwareInfo],
		['specLangSpectate', 'coordinator', 'interfaces', IHardwareInfoProvider]
	];
	HardwareInfo is info: ();
	replace Function of HardwareInfo is hardwareInfo(){ info }
}

Class of IProcessNavigator is FakeNavigator{
	replace [String] is namespace: ['specLangSpectate', 'tests'];
	merge [[String]] is using: [['specLangSpectate', 'coordinator', 'interfaces', IProcessNavigator]];
	Int is lastPid: 0;
	Boolean is lastGroup: false;
	replace Function is openMiniMonitor(Int is pid, String is _name, String is _user, String is _group, Int is _ppid){
		lastPid: pid;
		lastGroup: false;
	}
	replace Function is openGroupMiniMonitor(Int is pid, String is _name, String is _user, String is _group, Int is _ppid){
		lastPid: pid;
		lastGroup: true;
	}
}

Class of IMiniMonitorWindowPort is FakeMiniWindowPort{
	replace [String] is namespace: ['specLangSpectate', 'tests'];
	merge [[String]] is using: [['specLangSpectate', 'coordinator', 'interfaces', [IMiniMonitorCoordinator, IMiniMonitorWindowPort, INetMiniMonitorCoordinator]]];
	String is openedKey: '';
	String is openedNetKey: '';
	String is lastKey: '';
	Boolean is lastPinned: false;
	Int is lastOpacity: 100;
	String is closedKey: '';
	replace Function is openWindow(IMiniMonitorCoordinator is _mini, String is key){ openedKey: key; }
	replace Function is openNetWindow(INetMiniMonitorCoordinator is _mini, String is key){ openedNetKey: key; }
	replace Function is setPinned(String is key, Boolean is pinned){ lastKey: key; lastPinned: pinned; }
	replace Function is setOpacity(String is key, Int is percent){ lastKey: key; lastOpacity: percent; }
	replace Function is close(String is key){ closedKey: key; }
}

Class of IRefreshListener is FakeRefreshListener{
	replace [String] is namespace: ['specLangSpectate', 'tests'];
	merge [[String]] is using: [['specLangSpectate', 'coordinator', 'interfaces', IRefreshListener]];
	Int is lastMs: 0;
	replace Function is onRefreshMsChanged(Int is ms){ lastMs: ms; }
}

Class of ICpuTempProvider is FakeCpuTempProvider{
	replace [String] is namespace: ['specLangSpectate', 'tests'];
	merge [[String]] is using: [['specLangSpectate', 'coordinator', 'interfaces', ICpuTempProvider]];
	Float is tempC: 50.0;
	replace Function of Float is sampleC(){ tempC }
}

Class of ICpuFreqProvider is FakeCpuFreqProvider{
	replace [String] is namespace: ['specLangSpectate', 'tests'];
	merge [[String]] is using: [['specLangSpectate', 'coordinator', 'interfaces', ICpuFreqProvider]];
	Int is mhz: 3200;
	replace Function of Int is sampleMhz(){ mhz }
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
	replace Function of Int is pidMemoryKb(Int is pid){ if { pid == 1 } then { return 2560; } return 0; }
	replace Function of Int is pidCpuTimeUs(Int is pid){ if { pid == 1 } then { return 1200000; } return 0; }
	replace Function of Boolean is supportsAction(ProcessAction is action){ return (supportedMask & action:value()) != 0; }
	replace Function of Boolean is sendAction(Int is pid, ProcessAction is action){ lastActionPid: pid; lastAction: action; return true; }
	replace Function of Int is selfPid(){ myPid }
	replace Function of Int is threadCount(){ cores }
	replace Function of String is currentUser(){ userName }
	replace Function of Boolean is canInspectPid(Int is pid){ return pid > 0; }
	replace Function of Array of Int is pidIoBytes(Int is _pid){ return Array([1048576, 524288]); }
	replace Function of Int is pidGpuPct(Int is _pid){ return -1; }
	replace Function of Array of String is pidDetails(Int is _pid){ return Array(['C:\\app.exe', '1700000000000', '32', '42']); }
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

## In-memory fake [ISystemNetworkProvider] for headless [SystemNetworkCoordinator] tests.
Class of ISystemNetworkProvider is FakeSystemNetworkProvider{
	replace [String] is namespace: ['specLangSpectate', 'tests'];
	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [HostStatus, NetInterfaceStats]],
		['specLangSpectate', 'coordinator', 'interfaces', ISystemNetworkProvider]
	];
	HostStatus is status: ();
	Array of NetInterfaceStats is ifaces: Array();
	replace Function of HostStatus is hostStatus(){ status }
	replace Function of Array of NetInterfaceStats is network(){ ifaces }
}
