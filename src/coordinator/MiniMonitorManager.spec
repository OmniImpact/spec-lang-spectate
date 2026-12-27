#! Package specLangSpectate:coordinator
#! Unit-testable coordinator managing open mini-monitor windows, sampling keys, and refresh fan-out.

## Coordinates mini-monitor lifecycle, snapshot routing, and thread-safe key tracking.
Class of IProcessNavigator, IRefreshListener is MiniMonitorManager{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'struct', [Array, Map]],
		['base', 'sys', SpinLock],
		['specLangSpectate', 'coordinator', [ActivityCoordinator, MiniMonitorCoordinator, SystemNetworkCoordinator]],
		['specLangSpectate', 'coordinator', 'interfaces', [
			IActivitySettingsStore, IClock, IIconProvider, IMiniMonitorWindowPort, IProcessNavigator, IProcessProvider, IRefreshListener
		]],
		['specLangSpectate', 'model', [ProcessDetailSnapshot]],
		['specLangSpectate', 'util', FormatUtil]
	];

	local IProcessProvider is procProvider;
	local IClock is clock;
	local IIconProvider is icons;
	local IActivitySettingsStore is settingsStore;
	local IMiniMonitorWindowPort is windowPort;
	local ActivityCoordinator is actCoord;
	local SystemNetworkCoordinator is sysNetCoord;
	local Map[String, MiniMonitorCoordinator] is coords: Map();
	local SpinLock is keysLock: ();
	local Array of String is openKeys: Array();
	local Int is currentRateMs: 1000;

	## Initializes [MiniMonitorManager] with injected ports.
	replace Function is init(
		IProcessProvider is procProvider,
		IClock is clock,
		IIconProvider is icons,
		IActivitySettingsStore is settingsStore,
		IMiniMonitorWindowPort is windowPort,
		ActivityCoordinator is actCoord,
		SystemNetworkCoordinator is sysNetCoord,
		Int is initialRateMs: 1000
	){
		:procProvider: procProvider;
		:clock: clock;
		:icons: icons;
		:settingsStore: settingsStore;
		:windowPort: windowPort;
		:actCoord: actCoord;
		:sysNetCoord: sysNetCoord;
		currentRateMs: if({ initialRateMs > 0 }, { initialRateMs }, { 1000 });
	}

	local held Function of String is keyFor(Int is pid, Boolean is asGroup){
		return if({ asGroup }, { "g:{{pid}}" }, { "p:{{pid}}" });
	}

	local Function is openFor(Int is pid, String is name, String is user, String is group, Int is ppid, Boolean is asGroup){
		local String is key: MiniMonitorManager:keyFor(pid: pid, asGroup: asGroup);
		if { coords:has(key: key) } then { return; }
		local MiniMonitorCoordinator is mc: (
			windowKey: key,
			pid: pid,
			name: name,
			provider: procProvider,
			clock: clock,
			icons: icons,
			windowPort: windowPort,
			windowSec: settingsStore:loadChartWindowSec(),
			refreshMs: currentRateMs,
			user: user,
			group: group,
			ppid: ppid,
			includeChildren: asGroup
		);
		if { mc:hasExited() } then { return; }
		mc:updateSystemSeries(
			gpuUsage: actCoord:gpuUsageSeries:current(),
			gpuMem: actCoord:gpuMemorySeries:current(),
			gpuMemMax: actCoord:gpuMemoryMaxGb:current(),
			net: sysNetCoord:networkSeries:current(),
			netMax: sysNetCoord:networkMaxMb:current()
		);
		coords:set(key: key, value: mc);
		keysLock:lock();
		openKeys:add(item: key);
		keysLock:unlock();
		windowPort:openWindow(mini: mc, key: key);
	}

	replace Function is openMiniMonitor(Int is pid, String is name, String is user, String is group, Int is ppid){
		openFor(pid: pid, name: name, user: user, group: group, ppid: ppid, asGroup: false);
	}

	replace Function is openGroupMiniMonitor(Int is pid, String is name, String is user, String is group, Int is ppid){
		openFor(pid: pid, name: name, user: user, group: group, ppid: ppid, asGroup: true);
	}

	## Removes [key] from the active mini-monitor registry and thread-safe sampling list.
	Function is unregister(String is key){
		coords:remove(key: key);
		keysLock:lock();
		local Int is i: 0;
		while { i < openKeys:length() } {
			if { openKeys:get(index: i, default: '') == key } then {
				openKeys:removeAt(index: i);
			} else {
				i++;
			}
		}
		keysLock:unlock();
	}

	## Propagates updated refresh rate [ms] to all open mini-monitors.
	replace Function is onRefreshMsChanged(Int is ms){
		if { ms <= 0 } then { return; }
		currentRateMs: ms;
		if { coords:length() == 0 } then { return; }
		local Array of String is ks: coords:keys();
		local MiniMonitorCoordinator is fallback: (
			pid: 0, name: '', provider: procProvider, clock: clock, icons: icons, windowPort: windowPort
		);
		times ks:length() { (Int is i)
			local String is k: ks:get(index: i, default: '');
			if { coords:has(key: k) } then {
				coords:get(key: k, default: fallback):setRefreshMs(ms: ms);
			}
		}
	}

	## Samples all currently open mini-monitors safely from a background sampler thread.
	Function of [ProcessDetailSnapshot] is sampleOpen(IProcessProvider is workerProvider, IClock is workerClock){
		local Array of String is copy: Array();
		keysLock:lock();
		times openKeys:length() { (Int is i)
			copy:add(item: openKeys:get(index: i, default: ''));
		}
		keysLock:unlock();
		local [ProcessDetailSnapshot] is out: [];
		times copy:length() { (Int is mi)
			local String is k: copy:get(index: mi, default: '');
			if { k:length() > 2 } then {
				local Boolean is isGrp: k:startsWith(prefix: 'g:');
				local Int is mp: FormatUtil:parsePid(raw: k:substring(start: 2, end: k:length()));
				if { mp > 0 } then {
					out:push(item: MiniMonitorCoordinator:sampleSnapshot(
						provider: workerProvider, clock: workerClock, pid: mp, name: '', includeChildren: isGrp
					));
				}
			}
		}
		return out;
	}

	## Applies a batch of mini-monitor snapshots and syncs system fallback series on the UI thread.
	Function is applySnapshots([ProcessDetailSnapshot] is snaps){
		if { coords:length() == 0 } then { return; }
		local Array of String is ks: coords:keys();
		local MiniMonitorCoordinator is fallback: (
			pid: 0, name: '', provider: procProvider, clock: clock, icons: icons, windowPort: windowPort
		);
		times snaps:length() { (Int is i)
			local ProcessDetailSnapshot is ds: snaps:get(index: i);
			local String is key: MiniMonitorManager:keyFor(pid: ds:pid(), asGroup: ds:isGroup());
			if { coords:has(key: key) } then {
				coords:get(key: key, default: fallback):applySnapshot(snap: ds);
			}
		}
		times ks:length() { (Int is j)
			local String is k: ks:get(index: j, default: '');
			if { coords:has(key: k) } then {
				coords:get(key: k, default: fallback):updateSystemSeries(
					gpuUsage: actCoord:gpuUsageSeries:current(),
					gpuMem: actCoord:gpuMemorySeries:current(),
					gpuMemMax: actCoord:gpuMemoryMaxGb:current(),
					net: sysNetCoord:networkSeries:current(),
					netMax: sysNetCoord:networkMaxMb:current()
				);
			}
		}
	}
}
