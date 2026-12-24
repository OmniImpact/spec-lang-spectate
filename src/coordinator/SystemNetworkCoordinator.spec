#! Package specLangSpectate:coordinator
#! Coordinator managing host details, uptime/load averages, and unstacked RX/TX network charts.

## Implementation of [ISystemNetworkCoordinator].
Class of ISystemNetworkCoordinator is SystemNetworkCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'chart', [ChartColor, ChartSeries]],
		['base', 'signal', [FloatEmitter, ListEmitter, TextEmitter]],
		['base', 'struct', [Array, Map]],
		['base', 'sys', [HardwareInfo, HostStatus, NetInterfaceStats, as Time()]],
		['specLangSpectate', 'coordinator', 'interfaces', [ISystemNetworkCoordinator, ISystemNetworkProvider]],
		['specLangSpectate', 'model', [NetInterfaceRow, NetworkSnapshot]],
		['specLangSpectate', 'util', [FormatUtil, MonitorLabels]]
	];

	local ISystemNetworkProvider is provider;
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
	replace ListEmitter of ChartSeries is networkSeries: ();
	replace FloatEmitter is networkMaxMb: (initial: 1.0);
	replace ListEmitter of NetInterfaceRow is interfaces: ();
	replace TextEmitter is footerSummary: (initial: '');

	## Initializes [SystemNetworkCoordinator] with [provider], [hardwareInfo], and optional [refreshMs].
	##
	## @param provider: Outbound host status and network counter port.
	## @param hardwareInfo: Static host hardware and platform metadata.
	## @param refreshMs: Active polling interval in milliseconds.
	replace Function is init(
		ISystemNetworkProvider is provider,
		HardwareInfo is hardwareInfo: (),
		Int is refreshMs: 1000
	){
		:provider: provider;
		:refreshMs: if { refreshMs > 0 } then { refreshMs } else { 1000 };
		if { hardwareInfo:hostname:length() > 0 } then { hostnameLabel:emit(value: hardwareInfo:hostname); }
		if { hardwareInfo:osName:length() > 0 } then { osLabel:emit(value: hardwareInfo:osName); }
		if { hardwareInfo:kernel:length() > 0 } then { kernelLabel:emit(value: hardwareInfo:kernel); }
		if { hardwareInfo:arch:length() > 0 } then { archLabel:emit(value: hardwareInfo:arch); }
		if { hardwareInfo:cpuModel:length() > 0 } then { cpuLabel:emit(value: hardwareInfo:cpuModel); }
		if { hardwareInfo:gpuModel:length() > 0 } then { gpuLabel:emit(value: hardwareInfo:gpuModel); }
		applySnapshot(snap: SystemNetworkCoordinator:sampleSnapshot(provider: provider));
	}

	## Samples host status and network counters via [provider].
	##
	## @param provider: Outbound host and network telemetry port.
	## @return: Thread-safe [NetworkSnapshot] with monotonic timestamp.
	held Function of NetworkSnapshot is sampleSnapshot(ISystemNetworkProvider is provider){
		return NetworkSnapshot(
			hostStatus: provider:hostStatus(),
			interfaces: provider:network(),
			sampledAtMs: Time:monotonicMs()
		);
	}

	## Updates the active refresh interval used to bound network history length.
	##
	## @param ms: New refresh interval in milliseconds (ignored when `<= 0`).
	Function is setRefreshMs(Int is ms){
		if { ms <= 0 } then { return; }
		refreshMs: ms;
		local Int is cap: sampleCap();
		while { rxHist:length() > cap } { rxHist:removeAt(index: 0); }
		while { txHist:length() > cap } { txHist:removeAt(index: 0); }
		publishChart();
	}

	local Function of Int is sampleCap(){
		local Int is cap: (30 * 1000) / refreshMs;
		if { cap < 5 } then { return 5; }
		if { cap > 300 } then { return 300; }
		return cap;
	}

	local Function is publishChart(){
		local Float is peak: 0.0;
		times rxHist:length() { (Int is i)
			local Float is v: rxHist:get(index: i, default: 0.0);
			if { v > peak } then { peak: v; }
		}
		times txHist:length() { (Int is j)
			local Float is v: txHist:get(index: j, default: 0.0);
			if { v > peak } then { peak: v; }
		}
		local Float is ceilY: if { peak < 0.8 } then { 1.0 } else { peak * 1.2 };
		networkMaxMb:emit(value: ceilY);
		local Array of Float is rxCopy: Array();
		times rxHist:length() { (Int is i) rxCopy:add(item: rxHist:get(index: i, default: 0.0)); }
		local Array of Float is txCopy: Array();
		times txHist:length() { (Int is j) txCopy:add(item: txHist:get(index: j, default: 0.0)); }
		networkSeries:emit(value: [
			ChartSeries(name: MonitorLabels:RX, color: ChartColor:PASSIVE, values: rxCopy, strokeWidthPt: 1.8),
			ChartSeries(name: MonitorLabels:TX, color: ChartColor:ALERT, values: txCopy, strokeWidthPt: 1.8)
		]);
	}

	## Applies a fresh [NetworkSnapshot], computing RX/TX throughput deltas and updating host vitals.
	##
	## @param snap: Latest host status and network interface counters snapshot.
	Function is applySnapshot(NetworkSnapshot is snap){
		local HostStatus is hs: snap:hostStatus;
		uptimeLabel:emit(value: FormatUtil:formatUptime(seconds: hs:uptimeSec));
		local String is l1: if { hs:load1:length() > 0 } then { hs:load1 } else { '0.00' };
		local String is l5: if { hs:load5:length() > 0 } then { hs:load5 } else { '0.00' };
		local String is l15: if { hs:load15:length() > 0 } then { hs:load15 } else { '0.00' };
		loadAvgLabel:emit(value: "{{l1}} · {{l5}} · {{l15}}");

		local Int is elapsedMs: if { prevSampleMs > 0 && snap:sampledAtMs > prevSampleMs } then { snap:sampledAtMs - prevSampleMs } else { 0 };
		local Map[String, NetInterfaceStats] is nextPrev: Map();
		local [NetInterfaceRow] is rows: [];
		local Int is aggRxTenths: 0;
		local Int is aggTxTenths: 0;
		local Int is aggRxBytes: 0;
		local Int is aggTxBytes: 0;

		times snap:interfaces:length() { (Int is i)
			local NetInterfaceStats is st: snap:interfaces:get(index: i);
			nextPrev:set(key: st:name, value: st);
			aggRxBytes: aggRxBytes + st:rxBytes;
			aggTxBytes: aggTxBytes + st:txBytes;
			local Int is rxTenths: 0;
			local Int is txTenths: 0;
			if { elapsedMs > 0 && prevByName:has(key: st:name) } then {
				local NetInterfaceStats is prev: prevByName:get(key: st:name, default: st);
				local Int is dRx: st:rxBytes - prev:rxBytes;
				local Int is dTx: st:txBytes - prev:txBytes;
				if { dRx > 0 } then { rxTenths: (dRx * 10000) / (elapsedMs * 1048576); }
				if { dTx > 0 } then { txTenths: (dTx * 10000) / (elapsedMs * 1048576); }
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
		prevSampleMs: snap:sampledAtMs;

		local Int is cap: sampleCap();
		rxHist:add(item: (aggRxTenths as Float) / 10.0);
		txHist:add(item: (aggTxTenths as Float) / 10.0);
		while { rxHist:length() > cap } { rxHist:removeAt(index: 0); }
		while { txHist:length() > cap } { txHist:removeAt(index: 0); }

		networkTitle:emit(value: "{{MonitorLabels:NETWORK}} · {{MonitorLabels:RX}} {{FormatUtil:formatRateMb(tenths: aggRxTenths)}} · {{MonitorLabels:TX}} {{FormatUtil:formatRateMb(tenths: aggTxTenths)}}");
		interfaces:emit(value: rows);
		local Int is count: rows:length();
		local String is noun: if { count == 1 } then { 'interface' } else { 'interfaces' };
		footerSummary:emit(value: "{{count}} {{noun}} · Total {{MonitorLabels:RX}} {{FormatUtil:formatGbFromBytes(bytes: aggRxBytes)}} · {{MonitorLabels:TX}} {{FormatUtil:formatGbFromBytes(bytes: aggTxBytes)}}");
		publishChart();
	}
}
