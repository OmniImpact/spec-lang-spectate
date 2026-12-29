#! Package specLangSpectate:tools
#! Headless screenshot generator rendering mocked Spectate tabs to PNGs in `docs/images/`.

## Renders LIGHT and DARK mocked previews of Spectate's tabs via `base:suit:SuitSnapshot`.
Class is GenScreenshots{
	replace [String] is namespace: ['specLangSpectate', 'tools'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['base', 'struct', Array],
		['base', 'suit', [SuitSnapshot, Theme]],
		['base', 'suit', 'layout', Node],
		['base', 'sys', [
			DiskIoStats, DiskPartition, GpuStats, HardwareInfo, HostStatus,
			MemoryStats, NetInterfaceStats, ProcessInfo
		]],
		['specLangSpectate', 'adapter', [ChartUiAdapter, ProcessUiAdapter]],
		['specLangSpectate', 'coordinator', [
			ActivityCoordinator, DiskCoordinator, ProcessCoordinator, ShellCoordinator, SystemNetworkCoordinator
		]],
		['specLangSpectate', 'model', [
			CoreCpuSnapshot, DiskSnapshot, NetworkSnapshot, ProcessSnapshot
		]],
		['specLangSpectate', 'util', IconCatalog],
		['specLangSpectate', 'view', AppView]
	];

	local held Function is seedActivity(ActivityCoordinator is act){
		local Array of Int is idls: Array([0, 0, 0, 0, 0, 0, 0, 0]);
		local Array of Int is busys: Array([
			420, 610, 280, 520, 350, 740, 190, 480,
			510, 680, 310, 590, 410, 820, 240, 540,
			380, 720, 450, 640, 320, 790, 270, 610
		]);
		local Int is t: 0;
		while { t < 24 } {
			local Int is tot: (t + 1) * 1000;
			times 8 { (Int is c)
				local Int is busy: busys:get(index: (t + c * 3) % 24, default: 350);
				if { c == 1 || c == 5 } then { busy: busy + 160; }
				if { busy > 950 } then { busy: 950; }
				idls:set(index: c, item: idls:get(index: c, default: 0) + (1000 - busy));
			}
			act:applySnapshot(snap: CoreCpuSnapshot(
				coreTotals: Array([tot, tot, tot, tot, tot, tot, tot, tot]),
				coreIdles: Array([
					idls:get(index: 0, default: 0), idls:get(index: 1, default: 0),
					idls:get(index: 2, default: 0), idls:get(index: 3, default: 0),
					idls:get(index: 4, default: 0), idls:get(index: 5, default: 0),
					idls:get(index: 6, default: 0), idls:get(index: 7, default: 0)
				]),
				sampledAtMs: (t + 1) * 1000
			));
			local Int is gb: 1048576;
			local Int is usedKb: (10 + ((t % 5) * 1)) * gb + (t * 60000);
			act:applyMemorySnapshot(snap: MemoryStats(
				totalKb: 32 * gb,
				freeKb: 32 * gb - usedKb - 2 * gb - 5 * gb,
				availableKb: 19 * gb,
				buffersKb: 2 * gb,
				cachedKb: 5 * gb,
				swapTotalKb: 8 * gb,
				swapFreeKb: 6 * gb + 700000
			));
			local Int is vUsed: (1 + (t % 3)) * 536870912 + (t * 40000000);
			act:applyGpuSnapshot(snap: GpuStats(
				present: true,
				usagePct: (22 + ((t * 9) % 48)) as Float,
				vramUsedBytes: vUsed,
				vramTotalBytes: 8 * 1073741824,
				tempC: 56.0 + ((t % 7) as Float) * 1.4,
				clockMhz: 1850 + ((t * 45) % 620)
			));
			act:applyCpuTempSnapshot(tempC: 61.5 + ((t % 6) as Float) * 1.2);
			act:applyCpuFreqSnapshot(mhz: 3650 + ((t * 50) % 750));
			t++;
		}
	}

	local held Function is seedDisk(DiskCoordinator is disk){
		local Int is gb: 1073741824;
		local Int is mb: 1048576;
		local Array of DiskPartition is parts: Array([
			DiskPartition(
				device: '/dev/nvme0n1p6', mount: '/', fsType: 'ext4',
				totalBytes: 872 * gb, usedBytes: 312 * gb, availBytes: 560 * gb,
				parentDisk: 'nvme0n1', diskModel: 'Micron_MTFDKBA1T0QHK', mediaType: 'NVMe',
				diskTotalBytes: 954 * gb, mounted: true
			),
			DiskPartition(
				device: '/dev/nvme0n1p4', mount: '/boot/efi', fsType: 'vfat',
				totalBytes: 320 * mb, usedBytes: 8 * mb, availBytes: 312 * mb,
				parentDisk: 'nvme0n1', diskModel: 'Micron_MTFDKBA1T0QHK', mediaType: 'NVMe',
				diskTotalBytes: 954 * gb, mounted: true
			),
			DiskPartition(
				device: '/dev/nvme0n1p1', mount: '', fsType: '',
				totalBytes: 1 * gb, usedBytes: 0, availBytes: 0,
				parentDisk: 'nvme0n1', diskModel: 'Micron_MTFDKBA1T0QHK', mediaType: 'NVMe',
				diskTotalBytes: 954 * gb, mounted: false
			),
			DiskPartition(
				device: '/dev/nvme0n1p5', mount: '', fsType: '',
				totalBytes: 16 * gb, usedBytes: 0, availBytes: 0,
				parentDisk: 'nvme0n1', diskModel: 'Micron_MTFDKBA1T0QHK', mediaType: 'NVMe',
				diskTotalBytes: 954 * gb, mounted: false
			)
		]);
		local Int is rAcc: 0;
		local Int is wAcc: 0;
		local Int is t: 0;
		while { t < 24 } {
			rAcc: rAcc + (2 + ((t * 5) % 18)) * mb;
			wAcc: wAcc + (1 + ((t * 3) % 11)) * mb;
			local Array of DiskIoStats is ios: Array([
				DiskIoStats(device: 'nvme0n1p6', reads: 1000 + t * 40, writes: 600 + t * 22, readBytes: rAcc, writeBytes: wAcc, ioMs: t * 140),
				DiskIoStats(device: 'nvme0n1p4', reads: 120 + t, writes: 20, readBytes: 40 * mb + t * 65536, writeBytes: 8 * mb, ioMs: t * 4)
			]);
			disk:applySnapshot(snap: DiskSnapshot(partitions: parts, ioStats: ios, sampledAtMs: (t + 1) * 1000));
			t++;
		}
	}

	local held Function is seedNetwork(SystemNetworkCoordinator is sn){
		local Int is gb: 1073741824;
		local Int is mb: 1048576;
		local Array of Int is rxWave: Array([2, 3, 5, 4, 8, 12, 9, 6, 4, 3, 6, 11, 14, 10, 7, 5, 8, 6, 4, 9, 13, 8, 5, 4]);
		local Array of Int is txWave: Array([1, 1, 2, 1, 3, 4, 2, 2, 1, 1, 3, 5, 4, 2, 2, 1, 3, 2, 1, 4, 5, 3, 2, 1]);
		local Int is rxA: 55 * gb;
		local Int is txA: 13 * gb;
		local Int is t: 0;
		while { t < 24 } {
			rxA: rxA + rxWave:get(index: t, default: 2) * mb;
			txA: txA + txWave:get(index: t, default: 1) * mb;
			sn:applySnapshot(snap: NetworkSnapshot(
				hostStatus: HostStatus(uptimeSec: 7 * 86400 + 13 * 3600 + 27 * 60 + t, load1: '0.63', load5: '0.65', load15: '0.72'),
				interfaces: Array([
					NetInterfaceStats(name: 'wlp98s0', rxBytes: rxA, txBytes: txA, isUp: true, speedMbps: 1200)
				]),
				sampledAtMs: (t + 1) * 1000
			));
			t++;
		}
	}

	local held Function of Array of ProcessInfo is mockProcs(){
		return Array([
			ProcessInfo(pid: 1, ppid: 0, name: 'systemd', user: 'root', group: 'root'),
			ProcessInfo(pid: 412, ppid: 1, name: 'kwin_wayland', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 518, ppid: 412, name: 'plasmashell', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 1024, ppid: 518, name: 'spectate', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 2048, ppid: 518, name: 'firefox', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 2099, ppid: 2048, name: 'Web Content', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 2110, ppid: 2048, name: 'Isolated Web Co', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 3001, ppid: 518, name: 'konsole', user: 'daniel', group: 'daniel'),
			ProcessInfo(pid: 3012, ppid: 3001, name: 'bash', user: 'daniel', group: 'daniel')
		]);
	}

	local held Function is seedProcesses(ProcessCoordinator is proc){
		local Array of ProcessInfo is procs: GenScreenshots:mockProcs();
		proc:applySnapshot(snap: ProcessSnapshot(
			procs: procs,
			cpuUs: Array([100000, 4200000, 2100000, 680000, 8900000, 5200000, 3100000, 450000, 120000]),
			memKb: Array([18432, 348160, 412672, 48128, 1245184, 684032, 492032, 84992, 8192]),
			inspectable: Array([false, true, true, true, true, true, true, true, true]),
			sampledAtMs: 1000
		));
		proc:applySnapshot(snap: ProcessSnapshot(
			procs: procs,
			cpuUs: Array([105000, 4310000, 2140000, 725000, 9120000, 5390000, 3210000, 460000, 121000]),
			memKb: Array([18432, 348160, 412672, 48128, 1245184, 684032, 492032, 84992, 8192]),
			inspectable: Array([false, true, true, true, true, true, true, true, true]),
			sampledAtMs: 2000
		));
	}

	## Initializes [GenScreenshots] and renders all README screenshots into `docs/images/`.
	replace Function is init(){
		local MockSettings is settings: ();
		local MockClock is clock: ();
		local IconCatalog is icons: (preload: true);
		local HardwareInfo is hw: (
			cpuModel: 'AMD Ryzen AI MAX+ 392 w/ Radeon',
			gpuModel: 'Strix Halo [Radeon Graphics]',
			osName: 'Ubuntu 26.10',
			hostname: 'spectacular',
			kernel: '7.3.0-15-generic',
			arch: 'x86_64'
		);
		local MockHw is hwProv: (info: hw);

		local ShellCoordinator is shell: (store: settings, icons: icons);
		local ProcessCoordinator is proc: (
			processProvider: MockProcProv(procs: GenScreenshots:mockProcs()),
			clock: clock, icons: icons, navigator: MockNav()
		);
		local DiskCoordinator is disk: (diskProvider: MockDiskProv(), clock: clock);
		local ActivityCoordinator is act: (
			coreCpuProvider: MockCpuProv(), memoryProvider: MockMemProv(), gpuProvider: MockGpuProv(),
			cpuTempProvider: MockTempProv(), cpuFreqProvider: MockFreqProv(),
			settingsStore: settings, hardwareProvider: hwProv, icons: icons
		);
		local SystemNetworkCoordinator is sn: (provider: MockNetProv(), hardwareProvider: hwProv, clock: clock);

		GenScreenshots:seedProcesses(proc: proc);
		GenScreenshots:seedActivity(act: act);
		GenScreenshots:seedDisk(disk: disk);
		GenScreenshots:seedNetwork(sn: sn);

		local ProcessUiAdapter is procUi: (proc: proc);
		local ChartUiAdapter is charts: ();
		local AppView is view: (
			shell: shell, proc: proc, procUi: procUi, disk: disk,
			activity: act, sysNet: sn, charts: charts
		);
		local Node is root: view:onCreate();
		local Theme is dark: Theme:forPreset(preset: ThemePreset:DARK);
		local Theme is light: Theme:forPreset(preset: ThemePreset:LIGHT);

		shell:onTabChange(idx: 2);
		SuitSnapshot:savePng(root: root, theme: dark, path: 'docs/images/activity-dark.png', width: 600, height: 750);
		shell:toggleTheme();
		SuitSnapshot:savePng(root: root, theme: light, path: 'docs/images/activity-light.png', width: 600, height: 750);
		shell:toggleTheme();

		shell:onTabChange(idx: 3);
		SuitSnapshot:savePng(root: root, theme: dark, path: 'docs/images/disk-dark.png', width: 600, height: 750);

		shell:onTabChange(idx: 4);
		SuitSnapshot:savePng(root: root, theme: dark, path: 'docs/images/network-dark.png', width: 600, height: 750);

		shell:onTabChange(idx: 0);
		SuitSnapshot:savePng(root: root, theme: dark, path: 'docs/images/process-tree-dark.png', width: 600, height: 750);

		shell:onTabChange(idx: 1);
		SuitSnapshot:savePng(root: root, theme: dark, path: 'docs/images/process-grid-dark.png', width: 600, height: 750);
	}
}

Class of IShellSettingsStore, IActivitySettingsStore is MockSettings{
	replace [String] is namespace: ['specLangSpectate', 'tools'];
	merge [[String]] is using: [
		['specLangSpectate', 'coordinator', 'interfaces', [IActivitySettingsStore, IShellSettingsStore]],
		['specLangSpectate', 'model', AppTheme]
	];
	replace Function of AppTheme is loadTheme(){ AppTheme:DARK }
	replace Function is saveTheme(AppTheme is _t){}
	replace Function of Int is loadRefreshRateMs(){ 1000 }
	replace Function is saveRefreshRateMs(Int is _ms){}
	replace Function of Int is loadChartWindowSec(){ 30 }
	replace Function is saveChartWindowSec(Int is _s){}
	replace Function of Boolean is loadShowCoreBars(){ true }
	replace Function is saveShowCoreBars(Boolean is _b){}
	replace Function of Int is loadSelectedTab(){ 2 }
	replace Function is saveSelectedTab(Int is _i){}
	replace Function of Boolean is loadShowCpuTemp(){ true }
	replace Function is saveShowCpuTemp(Boolean is _b){}
	replace Function of Boolean is loadTempUnitF(){ false }
	replace Function is saveTempUnitF(Boolean is _b){}
	replace Function of Boolean is loadShowSwap(){ true }
	replace Function is saveShowSwap(Boolean is _b){}
}

Class of IClock is MockClock{
	replace [String] is namespace: ['specLangSpectate', 'tools'];
	merge [[String]] is using: [['specLangSpectate', 'coordinator', 'interfaces', IClock]];
	replace Function of Int is monotonicMs(){ 1000 }
}

Class of IHardwareInfoProvider is MockHw{
	replace [String] is namespace: ['specLangSpectate', 'tools'];
	merge [[String]] is using: [
		['base', 'sys', HardwareInfo],
		['specLangSpectate', 'coordinator', 'interfaces', IHardwareInfoProvider]
	];
	HardwareInfo is info: ();
	replace Function of HardwareInfo is hardwareInfo(){ info }
}

Class of IProcessNavigator is MockNav{
	replace [String] is namespace: ['specLangSpectate', 'tools'];
	merge [[String]] is using: [['specLangSpectate', 'coordinator', 'interfaces', IProcessNavigator]];
	replace Function is openMiniMonitor(Int is _p, String is _n, String is _u, String is _g, Int is _pp){}
	replace Function is openGroupMiniMonitor(Int is _p, String is _n, String is _u, String is _g, Int is _pp){}
}

Class of IProcessProvider is MockProcProv{
	replace [String] is namespace: ['specLangSpectate', 'tools'];
	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [ProcessAction, ProcessInfo]],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessProvider]
	];
	Array of ProcessInfo is procs: Array();
	replace Function of Array of ProcessInfo is listProcesses(){ procs }
	replace Function of Int is pidMemoryKb(Int is _pid){ 65536 }
	replace Function of Int is pidCpuTimeUs(Int is _pid){ 100000 }
	replace Function of Boolean is supportsAction(ProcessAction is _action){ true }
	replace Function of Boolean is sendAction(Int is _pid, ProcessAction is _action){ true }
	replace Function of Int is selfPid(){ 1024 }
	replace Function of Int is threadCount(){ 8 }
	replace Function of String is currentUser(){ 'daniel' }
	replace Function of Boolean is canInspectPid(Int is _pid){ true }
	replace Function of Array of Int is pidIoBytes(Int is _pid){ Array([0, 0]) }
	replace Function of Int is pidGpuPct(Int is _pid){ -1 }
	replace Function of Array of String is pidDetails(Int is _pid){ Array() }
}

Class of IDiskProvider is MockDiskProv{
	replace [String] is namespace: ['specLangSpectate', 'tools'];
	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [DiskIoStats, DiskPartition]],
		['specLangSpectate', 'coordinator', 'interfaces', IDiskProvider]
	];
	replace Function of Boolean is supportsIo(){ true }
	replace Function of Array of DiskPartition is listPartitions(){ Array() }
	replace Function of Array of DiskIoStats is listDiskIo(){ Array() }
}

Class of ICoreCpuProvider is MockCpuProv{
	replace [String] is namespace: ['specLangSpectate', 'tools'];
	merge [[String]] is using: [
		['specLangSpectate', 'coordinator', 'interfaces', ICoreCpuProvider],
		['specLangSpectate', 'model', CoreCpuSnapshot]
	];
	replace Function of CoreCpuSnapshot is sample(){ CoreCpuSnapshot() }
}

Class of IMemoryProvider is MockMemProv{
	replace [String] is namespace: ['specLangSpectate', 'tools'];
	merge [[String]] is using: [
		['base', 'sys', MemoryStats],
		['specLangSpectate', 'coordinator', 'interfaces', IMemoryProvider]
	];
	replace Function of MemoryStats is sample(){ MemoryStats() }
}

Class of IGpuProvider is MockGpuProv{
	replace [String] is namespace: ['specLangSpectate', 'tools'];
	merge [[String]] is using: [
		['base', 'sys', GpuStats],
		['specLangSpectate', 'coordinator', 'interfaces', IGpuProvider]
	];
	replace Function of GpuStats is sample(){ GpuStats() }
}

Class of ICpuTempProvider is MockTempProv{
	replace [String] is namespace: ['specLangSpectate', 'tools'];
	merge [[String]] is using: [['specLangSpectate', 'coordinator', 'interfaces', ICpuTempProvider]];
	replace Function of Float is sampleC(){ 62.0 }
}

Class of ICpuFreqProvider is MockFreqProv{
	replace [String] is namespace: ['specLangSpectate', 'tools'];
	merge [[String]] is using: [['specLangSpectate', 'coordinator', 'interfaces', ICpuFreqProvider]];
	replace Function of Int is sampleMhz(){ 3850 }
}

Class of ISystemNetworkProvider is MockNetProv{
	replace [String] is namespace: ['specLangSpectate', 'tools'];
	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [HostStatus, NetInterfaceStats]],
		['specLangSpectate', 'coordinator', 'interfaces', ISystemNetworkProvider]
	];
	replace Function of HostStatus is hostStatus(){ HostStatus() }
	replace Function of Array of NetInterfaceStats is network(){ Array() }
}
