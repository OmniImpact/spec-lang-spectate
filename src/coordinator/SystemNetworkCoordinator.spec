#! Package specLangSpectate:coordinator
#! Coordinator managing host details, uptime/load averages, and unstacked RX/TX network data.

## Implementation of [ISystemNetworkCoordinator] and [IRefreshListener].
Class of ISystemNetworkCoordinator, IRefreshListener is SystemNetworkCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'signal', [FloatEmitter, ListEmitter, TextEmitter]],
		['base', 'struct', [Array, Map]],
		['base', 'sys', [HardwareInfo, HostStatus, NetInterfaceStats]],
		['specLangSpectate', 'coordinator', 'interfaces', [IClock, IHardwareInfoProvider, IRefreshListener, ISystemNetworkCoordinator, ISystemNetworkProvider]],
		['specLangSpectate', 'model', [ChartSeriesData, ChartSeriesRole, NetInterfaceRow, NetworkSnapshot]],
		['specLangSpectate', 'util', [FormatUtil, MetricMath, MonitorLabels]]
	];

	local ISystemNetworkProvider is provider;
	local IClock is clock;
	local Int is refreshMs: 1000;
	local Int is prevSampleMs: 0;
	local Map[String, NetInterfaceStats] is prevByName: Map();
	local Array of Float is rxHist: Array();
	local Array of Float is txHist: Array();

	replace TextEmitter is hostnameLabel: (initial: MonitorLabels:UNKNOWN);
	replace TextEmitter is osLabel: (initial: MonitorLabels:UNKNOWN);
	replace TextEmitter is kernelLabel: (initial: MonitorLabels:UNKNOWN);
	replace TextEmitter is archLabel: (initial: MonitorLabels:UNKNOWN);
	replace TextEmitter is cpuLabel: (initial: MonitorLabels:UNKNOWN);
	replace TextEmitter is gpuLabel: (initial: MonitorLabels:NONE_DETECTED);
	replace TextEmitter is uptimeLabel: (initial: '0s');
	replace TextEmitter is loadAvgLabel: (initial: '0.00 · 0.00 · 0.00');
	replace TextEmitter is networkTitle: (initial: MonitorLabels:NETWORK);
	replace ListEmitter of ChartSeriesData is networkSeries: ();
	replace FloatEmitter is networkMaxMb: (initial: 1.0);
	replace ListEmitter of NetInterfaceRow is interfaces: ();
	replace TextEmitter is footerSummary: (initial: '');

	## Initializes [SystemNetworkCoordinator] with [provider], [hardwareProvider], [clock], and [refreshMs].
	replace Function is init(
		ISystemNetworkProvider is provider,
		IHardwareInfoProvider is hardwareProvider,
		IClock is clock,
		Int is refreshMs: 1000
	){
		:provider: provider;
		:clock: clock;
		:refreshMs: if { refreshMs > 0 } then { refreshMs } else { 1000 };
		local HardwareInfo is hw: hardwareProvider:hardwareInfo();
		if { hw:hostname:length() > 0 } then { hostnameLabel:emit(value: hw:hostname); }
		if { hw:osName:length() > 0 } then { osLabel:emit(value: hw:osName); }
		if { hw:kernel:length() > 0 } then { kernelLabel:emit(value: hw:kernel); }
		if { hw:arch:length() > 0 } then { archLabel:emit(value: hw:arch); }
		if { hw:cpuModel:length() > 0 } then { cpuLabel:emit(value: hw:cpuModel); }
		if { hw:gpuModel:length() > 0 } then { gpuLabel:emit(value: hw:gpuModel); }
		applySnapshot(snap: SystemNetworkCoordinator:sampleSnapshot(provider: provider, clock: clock));
	}

	## Samples host status and network counters via [provider] and [clock].
	held Function of NetworkSnapshot is sampleSnapshot(ISystemNetworkProvider is provider, IClock is clock){
		return NetworkSnapshot(
			hostStatus: provider:hostStatus(),
			interfaces: provider:network(),
			sampledAtMs: clock:monotonicMs()
		);
	}

	## Handles refresh interval notifications from [ShellCoordinator].
	replace Function is onRefreshMsChanged(Int is ms){ setRefreshMs(ms: ms); }

	## Updates the active refresh interval used to bound network history length.
	Function is setRefreshMs(Int is ms){
		if { ms <= 0 } then { return; }
		refreshMs: ms;
		local Int is cap: MetricMath:sampleCap(windowSec: 30, refreshMs: refreshMs, minCap: 5, maxCap: 300);
		MetricMath:trimFloatHist(arr: rxHist, cap: cap);
		MetricMath:trimFloatHist(arr: txHist, cap: cap);
		publishChart();
	}

	local Function is publishChart(){
		local Float is peakRx: MetricMath:maxIn(arr: rxHist, floorVal: 0.0);
		local Float is peak: MetricMath:maxIn(arr: txHist, floorVal: peakRx);
		networkMaxMb:emit(value: if { peak < 0.8 } then { 1.0 } else { peak * 1.2 });
		networkSeries:emit(value: [
			ChartSeriesData(name: MonitorLabels:RX, values: MetricMath:copyFloatHist(src: rxHist), role: ChartSeriesRole:NET_RX),
			ChartSeriesData(name: MonitorLabels:TX, values: MetricMath:copyFloatHist(src: txHist), role: ChartSeriesRole:NET_TX)
		]);
	}

	## Applies a fresh [NetworkSnapshot], computing RX/TX throughput deltas and updating host vitals.
	Function is applySnapshot(NetworkSnapshot is snap){
		local HostStatus is hs: snap:hostStatus();
		uptimeLabel:emit(value: FormatUtil:formatUptime(seconds: hs:uptimeSec));
		local String is l1: if { hs:load1:length() > 0 } then { hs:load1 } else { '0.00' };
		local String is l5: if { hs:load5:length() > 0 } then { hs:load5 } else { '0.00' };
		local String is l15: if { hs:load15:length() > 0 } then { hs:load15 } else { '0.00' };
		loadAvgLabel:emit(value: "{{l1}} · {{l5}} · {{l15}}");

		local Int is elapsedMs: MetricMath:elapsedMs(prevMs: prevSampleMs, nowMs: snap:sampledAtMs());
		local Map[String, NetInterfaceStats] is nextPrev: Map();
		local [NetInterfaceRow] is rows: [];
		local Int is aggRxTenths: 0;
		local Int is aggTxTenths: 0;
		local Int is aggRxBytes: 0;
		local Int is aggTxBytes: 0;
		local Array of NetInterfaceStats is ifaces: snap:interfaces();

		times ifaces:length() { (Int is i)
			local NetInterfaceStats is st: ifaces:get(index: i);
			nextPrev:set(key: st:name, value: st);
			aggRxBytes: aggRxBytes + st:rxBytes;
			aggTxBytes: aggTxBytes + st:txBytes;
			local Int is rxTenths: 0;
			local Int is txTenths: 0;
			if { elapsedMs > 0 && prevByName:has(key: st:name) } then {
				local NetInterfaceStats is prev: prevByName:get(key: st:name, default: st);
				rxTenths: MetricMath:byteRateTenths(deltaBytes: st:rxBytes - prev:rxBytes, elapsedMs: elapsedMs);
				txTenths: MetricMath:byteRateTenths(deltaBytes: st:txBytes - prev:txBytes, elapsedMs: elapsedMs);
			}
			aggRxTenths: aggRxTenths + rxTenths;
			aggTxTenths: aggTxTenths + txTenths;
			local String is stText: if { st:isUp } then {
				if { st:speedMbps > 0 } then { "{{MonitorLabels:UP}} · {{st:speedMbps}} Mbps" } else { MonitorLabels:UP }
			} else { MonitorLabels:DOWN };
			rows:push(item: NetInterfaceRow(
				name: st:name,
				statusText: stText,
				ratesText: "{{MonitorLabels:RX}} {{FormatUtil:formatRateMb(tenths: rxTenths)}} · {{MonitorLabels:TX}} {{FormatUtil:formatRateMb(tenths: txTenths)}}",
				totalsText: "Total: {{FormatUtil:formatGbFromBytes(bytes: st:rxBytes)}} {{MonitorLabels:RX}} · {{FormatUtil:formatGbFromBytes(bytes: st:txBytes)}} {{MonitorLabels:TX}}"
			));
		}

		prevByName: nextPrev;
		prevSampleMs: snap:sampledAtMs();

		local Int is cap: MetricMath:sampleCap(windowSec: 30, refreshMs: refreshMs, minCap: 5, maxCap: 300);
		rxHist:add(item: (aggRxTenths as Float) / 10.0);
		txHist:add(item: (aggTxTenths as Float) / 10.0);
		MetricMath:trimFloatHist(arr: rxHist, cap: cap);
		MetricMath:trimFloatHist(arr: txHist, cap: cap);

		networkTitle:emit(value: "{{MonitorLabels:NETWORK}} · {{MonitorLabels:RX}} {{FormatUtil:formatRateMb(tenths: aggRxTenths)}} · {{MonitorLabels:TX}} {{FormatUtil:formatRateMb(tenths: aggTxTenths)}}");
		interfaces:emit(value: rows);
		local Int is count: rows:length();
		local String is noun: FormatUtil:pluralize(count: count, singular: 'interface', plural: 'interfaces');
		footerSummary:emit(value: "{{count}} {{noun}} · Total {{MonitorLabels:RX}} {{FormatUtil:formatGbFromBytes(bytes: aggRxBytes)}} · {{MonitorLabels:TX}} {{FormatUtil:formatGbFromBytes(bytes: aggTxBytes)}}");
		publishChart();
	}
}
