#! Package specLangSpectate:coordinator
#! Unit-testable coordinator managing open mini-monitor windows, sampling keys, and refresh fan-out.

## Coordinates mini-monitor lifecycle, snapshot routing, and thread-safe key tracking.
Class of IProcessNavigator, INetInterfaceNavigator, IRefreshListener is MiniMonitorManager{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [NetInterfaceStats, SpinLock]],
		['specLangSpectate', 'coordinator', [ActivityCoordinator, MiniMonitorCoordinator, NetMiniMonitorCoordinator, SystemNetworkCoordinator]],
		['specLangSpectate', 'coordinator', 'interfaces', [
			IActivitySettingsStore, IClock, IIconProvider, IMiniMonitorWindowPort,
			INetInterfaceNavigator, IProcessNavigator, IProcessProvider, IRefreshListener
		]],
		['specLangSpectate', 'model', [NetworkSnapshot, ProcessDetailSnapshot]],
		['specLangSpectate', 'util', FormatUtil]
	];

	local IProcessProvider is procProvider;
	local IClock is clock;
	local IIconProvider is icons;
	local IActivitySettingsStore is settingsStore;
	local IMiniMonitorWindowPort is windowPort;
	local ActivityCoordinator is actCoord;
	local SystemNetworkCoordinator is sysNetCoord;
	local [String: MiniMonitorCoordinator] is coords: ();
	local [String: NetMiniMonitorCoordinator] is netCoords: ();
	local SpinLock is keysLock: ();
	local [String] is openKeys: [];
	local [String] is openNetKeys: [];
	local Int is currentRateMs: 1000;
	local MiniMonitorCoordinator is fallbackCoord;
	local NetMiniMonitorCoordinator is fallbackNetCoord;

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
		fallbackCoord: (pid: 0, name: '', provider: procProvider, clock: clock, icons: icons, windowPort: windowPort);
		fallbackNetCoord: (ifaceName: '', icons: icons, windowPort: windowPort);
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
		openKeys:push(item: key);
		keysLock:unlock();
		windowPort:openWindow(mini: mc, key: key);
	}

	replace Function is openMiniMonitor(Int is pid, String is name, String is user, String is group, Int is ppid){
		openFor(pid: pid, name: name, user: user, group: group, ppid: ppid, asGroup: false);
	}

	replace Function is openGroupMiniMonitor(Int is pid, String is name, String is user, String is group, Int is ppid){
		openFor(pid: pid, name: name, user: user, group: group, ppid: ppid, asGroup: true);
	}

	replace Function is openInterfaceMonitor(String is name){
		if { name:length() == 0 } then { return; }
		local String is key: "n:{{name}}";
		if { netCoords:has(key: key) } then { return; }
		local NetMiniMonitorCoordinator is mc: (
			windowKey: key,
			ifaceName: name,
			icons: icons,
			windowPort: windowPort,
			windowSec: settingsStore:loadChartWindowSec(),
			refreshMs: currentRateMs
		);
		local NetworkSnapshot is latest: sysNetCoord:latestSnapshot();
		local Array of NetInterfaceStats is ifaces: latest:interfaces();
		times ifaces:length() { (Int is i)
			local NetInterfaceStats is st: ifaces:get(index: i);
			if { st:name == name } then {
				mc:applyStats(st: st, sampledAtMs: latest:sampledAtMs());
			}
		}
		netCoords:set(key: key, value: mc);
		keysLock:lock();
		openNetKeys:push(item: key);
		keysLock:unlock();
		windowPort:openNetWindow(mini: mc, key: key);
	}

	## Returns `true` when at least one process or group mini-monitor is open (thread-safe).
	Function of Boolean is hasOpenProcessMonitors(){
		keysLock:lock();
		local Boolean is any: openKeys:length() > 0;
		keysLock:unlock();
		return any;
	}

	## Returns `true` when at least one network interface mini-monitor is open (thread-safe).
	Function of Boolean is hasOpenNetMonitors(){
		keysLock:lock();
		local Boolean is any: openNetKeys:length() > 0;
		keysLock:unlock();
		return any;
	}

	## Removes [key] from the active mini-monitor registry and thread-safe sampling list.
	Function is unregister(String is key){
		coords:remove(key: key);
		netCoords:remove(key: key);
		keysLock:lock();
		local [String] is nextKeys: [];
		times openKeys:length() { (Int is i)
			local String is existing: openKeys:get(index: i, default: '');
			if { existing != key } then { nextKeys:push(item: existing); }
		}
		openKeys: nextKeys;
		local [String] is nextNetKeys: [];
		times openNetKeys:length() { (Int is i)
			local String is existing: openNetKeys:get(index: i, default: '');
			if { existing != key } then { nextNetKeys:push(item: existing); }
		}
		openNetKeys: nextNetKeys;
		keysLock:unlock();
	}

	## Propagates updated refresh rate [ms] to all open mini-monitors.
	replace Function is onRefreshMsChanged(Int is ms){
		if { ms <= 0 } then { return; }
		currentRateMs: ms;
		if { !coords:isEmpty() } then {
			local [String] is ks: coords:keys();
			times ks:length() { (Int is i)
				local String is k: ks:get(index: i, default: '');
				if { coords:has(key: k) } then {
					coords:get(key: k, default: fallbackCoord):setRefreshMs(ms: ms);
				}
			}
		}
		if { !netCoords:isEmpty() } then {
			local [String] is nks: netCoords:keys();
			times nks:length() { (Int is i)
				local String is nk: nks:get(index: i, default: '');
				if { netCoords:has(key: nk) } then {
					netCoords:get(key: nk, default: fallbackNetCoord):setRefreshMs(ms: ms);
				}
			}
		}
	}

	## Samples all currently open mini-monitors safely from a background sampler thread.
	Function of [ProcessDetailSnapshot] is sampleOpen(IProcessProvider is workerProvider, IClock is workerClock){
		local [String] is copy: [];
		keysLock:lock();
		times openKeys:length() { (Int is i)
			copy:push(item: openKeys:get(index: i, default: ''));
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
		if { !coords:isEmpty() } then {
			local [String] is ks: coords:keys();
			times snaps:length() { (Int is i)
				local ProcessDetailSnapshot is ds: snaps:get(index: i);
				local String is key: MiniMonitorManager:keyFor(pid: ds:pid(), asGroup: ds:isGroup());
				if { coords:has(key: key) } then {
					coords:get(key: key, default: fallbackCoord):applySnapshot(snap: ds);
				}
			}
			times ks:length() { (Int is j)
				local String is k: ks:get(index: j, default: '');
				if { coords:has(key: k) } then {
					coords:get(key: k, default: fallbackCoord):updateSystemSeries(
						gpuUsage: actCoord:gpuUsageSeries:current(),
						gpuMem: actCoord:gpuMemorySeries:current(),
						gpuMemMax: actCoord:gpuMemoryMaxGb:current(),
						net: sysNetCoord:networkSeries:current(),
						netMax: sysNetCoord:networkMaxMb:current()
					);
				}
			}
		}
		if { !netCoords:isEmpty() } then {
			local NetworkSnapshot is latestNet: sysNetCoord:latestSnapshot();
			local Array of NetInterfaceStats is ifaces: latestNet:interfaces();
			times ifaces:length() { (Int is i)
				local NetInterfaceStats is st: ifaces:get(index: i);
				local String is key: "n:{{st:name}}";
				if { netCoords:has(key: key) } then {
					netCoords:get(key: key, default: fallbackNetCoord):applyStats(st: st, sampledAtMs: latestNet:sampledAtMs());
				}
			}
		}
	}
}
