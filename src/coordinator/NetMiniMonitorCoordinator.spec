#! Package specLangSpectate:coordinator
#! Per-interface network mini-monitor coordinator implementing [INetMiniMonitorCoordinator].

## Tracks rolling RX/TX MB/s series and detailed interface counters/addresses for one interface.
Class of INetMiniMonitorCoordinator, IRefreshListener is NetMiniMonitorCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, FloatEmitter, ListEmitter, TextEmitter]],
		['base', 'struct', Array],
		['base', 'sys', NetInterfaceStats],
		['specLangSpectate', 'coordinator', MiniWindowControls],
		['specLangSpectate', 'coordinator', 'interfaces', [IIconProvider, IMiniMonitorWindowPort, INetMiniMonitorCoordinator, IRefreshListener]],
		['specLangSpectate', 'model', [ChartSeriesData, ChartSeriesRole]],
		['specLangSpectate', 'util', [FormatUtil, MetricMath, MonitorLabels]]
	];

	local String is ifaceName: '';
	local MiniWindowControls is winCtrl;
	local Int is windowSec: 30;
	local Int is refreshMs: 1000;
	local Int is prevSampleMs: 0;
	local NetInterfaceStats is prevStats: ();
	local Boolean is primed: false;
	local Array of Float is rxHist: Array();
	local Array of Float is txHist: Array();

	replace BoolEmitter is opacityOpen: (initial: false);
	replace FloatEmitter is opacityPct: (initial: 100.0);
	replace ListEmitter of ChartSeriesData is trafficSeries: ();
	replace FloatEmitter is trafficMaxMb: (initial: 1.0);
	replace TextEmitter is ratesTitle: (initial: MonitorLabels:NETWORK);
	replace TextEmitter is statusLabel: (initial: MonitorLabels:DOWN);
	replace TextEmitter is speedLabel: (initial: '—');
	replace TextEmitter is macLabel: (initial: '—');
	replace TextEmitter is ipv4Label: (initial: '—');
	replace TextEmitter is ipv6Label: (initial: '—');
	replace TextEmitter is totalsLabel: (initial: '');
	replace TextEmitter is packetsLabel: (initial: '');
	replace TextEmitter is errorsDropsLabel: (initial: '');

	## Initializes a network interface mini-monitor coordinator for [ifaceName].
	replace Function is init(
		String is windowKey: '',
		String is ifaceName,
		IIconProvider is icons,
		IMiniMonitorWindowPort is windowPort,
		Int is windowSec: 30,
		Int is refreshMs: 1000
	){
		local String is effKey: if({ windowKey:length() > 0 }, { windowKey }, { "n:{{ifaceName}}" });
		winCtrl: (windowKey: effKey, icons: icons, windowPort: windowPort);
		opacityOpen: winCtrl:opacityOpen;
		opacityPct: winCtrl:opacityPct;
		:ifaceName: ifaceName;
		:windowSec: if({ windowSec >= 5 }, { windowSec }, { 30 });
		:refreshMs: if({ refreshMs > 0 }, { refreshMs }, { 1000 });
		ratesTitle:emit(value: "{{ifaceName}} · {{MonitorLabels:RX}} 0.0 MB/s · {{MonitorLabels:TX}} 0.0 MB/s");
	}

	local Function of Int is sampleCap(){
		return MetricMath:sampleCap(windowSec: windowSec, refreshMs: refreshMs, minCap: 5, maxCap: 300);
	}

	local Function is publishChart(){
		local Float is peakRx: MetricMath:maxIn(arr: rxHist, floorVal: 0.0);
		local Float is peak: MetricMath:maxIn(arr: txHist, floorVal: peakRx);
		trafficMaxMb:emit(value: if { peak < 0.8 } then { 1.0 } else { peak * 1.2 });
		trafficSeries:emit(value: [
			ChartSeriesData(name: MonitorLabels:RX, values: MetricMath:copyFloatHist(src: rxHist), role: ChartSeriesRole:NET_RX),
			ChartSeriesData(name: MonitorLabels:TX, values: MetricMath:copyFloatHist(src: txHist), role: ChartSeriesRole:NET_TX)
		]);
	}

	## Updates the interface mini-monitor from a fresh [NetInterfaceStats] sample.
	Function is applyStats(NetInterfaceStats is st, Int is sampledAtMs){
		local Int is rxTenths: 0;
		local Int is txTenths: 0;
		local Int is elapsedMs: MetricMath:elapsedMs(prevMs: prevSampleMs, nowMs: sampledAtMs);
		if { primed && elapsedMs > 0 } then {
			rxTenths: MetricMath:byteRateTenths(deltaBytes: st:rxBytes - prevStats:rxBytes, elapsedMs: elapsedMs);
			txTenths: MetricMath:byteRateTenths(deltaBytes: st:txBytes - prevStats:txBytes, elapsedMs: elapsedMs);
		}
		prevStats: st;
		prevSampleMs: sampledAtMs;
		primed: true;

		local Int is cap: sampleCap();
		rxHist:add(item: (rxTenths as Float) / 10.0);
		txHist:add(item: (txTenths as Float) / 10.0);
		MetricMath:trimFloatHist(arr: rxHist, cap: cap);
		MetricMath:trimFloatHist(arr: txHist, cap: cap);

		ratesTitle:emit(value: "{{MonitorLabels:RX}} {{FormatUtil:formatRateMb(tenths: rxTenths)}} · {{MonitorLabels:TX}} {{FormatUtil:formatRateMb(tenths: txTenths)}}");
		statusLabel:emit(value: if { st:isUp } then { MonitorLabels:UP } else { MonitorLabels:DOWN });
		speedLabel:emit(value: if { st:speedMbps > 0 } then { "{{st:speedMbps}} Mbps" } else { '—' });
		macLabel:emit(value: if { st:mac:length() > 0 } then { st:mac } else { '—' });
		ipv4Label:emit(value: if { st:ipv4:length() > 0 } then { st:ipv4 } else { '—' });
		ipv6Label:emit(value: if { st:ipv6:length() > 0 } then { st:ipv6 } else { '—' });
		totalsLabel:emit(value: "{{MonitorLabels:RX}} {{FormatUtil:formatGbFromBytes(bytes: st:rxBytes)}} · {{MonitorLabels:TX}} {{FormatUtil:formatGbFromBytes(bytes: st:txBytes)}}");
		packetsLabel:emit(value: "{{MonitorLabels:RX}} {{st:rxPackets}} · {{MonitorLabels:TX}} {{st:txPackets}}");
		errorsDropsLabel:emit(value: "Err {{st:rxErrors}}/{{st:txErrors}} · Drop {{st:rxDrops}}/{{st:txDrops}}");
		publishChart();
	}

	## Updates the active refresh interval and trims rolling histories.
	replace Function is onRefreshMsChanged(Int is ms){ setRefreshMs(ms: ms); }

	## Updates refresh interval (ms) and trims rolling series.
	Function is setRefreshMs(Int is ms){
		if { ms <= 0 } then { return; }
		refreshMs: ms;
		local Int is cap: sampleCap();
		MetricMath:trimFloatHist(arr: rxHist, cap: cap);
		MetricMath:trimFloatHist(arr: txHist, cap: cap);
		publishChart();
	}

	replace Function of String is windowTitle(){ ifaceName }
	replace Function of String is pinIcon(){ winCtrl:pinIcon() }
	replace Function of String is opacityIcon(){ winCtrl:opacityIcon() }
	replace Function is togglePin(){ winCtrl:togglePin(); }
	replace Function is toggleOpacityPopover(){ winCtrl:toggleOpacityPopover(); }
	replace Function is onOpacityChange(Float is pct){ winCtrl:onOpacityChange(pct: pct); }
}
