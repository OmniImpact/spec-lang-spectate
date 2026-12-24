#! Package specLangSpectate:coordinator
#! Coordinator managing per-core CPU history, window duration, and reactive chart emitters.

## Implementation of [IActivityCoordinator].
Class of IActivityCoordinator is ActivityCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'chart', [ChartColor, ChartSeries, ChartViewport]],
		['base', 'signal', [BoolEmitter, FloatEmitter, ListEmitter, TextEmitter]],
		['base', 'struct', Array],
		['base', 'sys', [GpuStats, HardwareInfo, MemoryStats]],
		['specLangSpectate', 'coordinator', 'interfaces', [
			IActivityCoordinator, IActivitySettingsStore, ICoreCpuProvider, ICpuFreqProvider, ICpuTempProvider, IGpuProvider, IMemoryProvider
		]],
		['specLangSpectate', 'model', CoreCpuSnapshot],
		['specLangSpectate', 'util', [FormatUtil, MonitorIcons, MonitorLabels]]
	];

	local ICoreCpuProvider is coreCpuProvider;
	local IMemoryProvider is memoryProvider;
	local IGpuProvider is gpuProvider;
	local ICpuTempProvider is cpuTempProvider;
	local ICpuFreqProvider is cpuFreqProvider;
	local IActivitySettingsStore is settingsStore;
	local Int is windowSec: 30;
	local Int is refreshMs: 1000;
	local TextEmitter is windowLabelEm: (initial: '30s');
	local TextEmitter is windowInputEm: (initial: '30');
	local BoolEmitter is popoverOpenEm: (initial: false);
	local BoolEmitter is showCoreBarsEm: (initial: false);
	local BoolEmitter is showCpuTempEm: (initial: false);
	local BoolEmitter is centerTempEm: (initial: false);
	local FloatEmitter is cpuTempCEm: (initial: 0.0);
	local TextEmitter is cpuTempLabelEm: (initial: '--.-°C');
	local TextEmitter is cpuFreqLabelEm: (initial: MonitorLabels:TEMPERATURE);
	local BoolEmitter is showSwapEm: (initial: false);
	local FloatEmitter is swapUsedPctEm: (initial: 0.0);
	local TextEmitter is swapUsedLblEm: (initial: '0.0 GB');
	local TextEmitter is swapTotalLblEm: (initial: '0 GB');
	local Boolean is tempUnitF: false;
	local Float is lastTempC: -1.0;
	local ListEmitter of ChartSeries is cpuSeriesEm: ();
	local ListEmitter of Float is cpuCoreBarsEm: ();
	local ListEmitter of ChartSeries is memSeriesEm: ();
	local ListEmitter of ChartSeries is gpuUsageSeriesEm: ();
	local ListEmitter of ChartSeries is gpuMemSeriesEm: ();
	local FloatEmitter is maxStackedYEm: (initial: 100.0);
	local FloatEmitter is memMaxGbEm: (initial: 1.0);
	local FloatEmitter is gpuMemMaxGbEm: (initial: 1.0);
	local TextEmitter is summaryEm: (initial: '');
	local TextEmitter is cpuTitleEm: (initial: MonitorLabels:CPU_USAGE);
	local TextEmitter is memTitleEm: (initial: MonitorLabels:MEMORY);
	local TextEmitter is gpuUsageTitleEm: (initial: MonitorLabels:GPU_USAGE);
	local TextEmitter is gpuMemTitleEm: (initial: MonitorLabels:GPU_MEMORY);
	local HardwareInfo is hardwareInfo: ();
	local Array of Int is prevTotals: Array();
	local Array of Int is prevIdles: Array();
	local [Array of Float] is histories: [];
	local Array of Float is currentVals: Array();
	local Array of Float is memUsedHist: Array();
	local Array of Float is memBuffersHist: Array();
	local Array of Float is memCachedHist: Array();
	local Array of Float is gpuUsageHist: Array();
	local Array of Float is gpuMemHist: Array();
	local Boolean is gpuPresent: false;
	local Boolean is gpuHasVram: false;

	## Initializes [ActivityCoordinator] with telemetry providers, [settingsStore], [hardwareInfo], and [refreshMs].
	##
	## @param coreCpuProvider: Per-core CPU tick reader.
	## @param memoryProvider: System memory stats reader.
	## @param gpuProvider: GPU utilization and VRAM stats reader.
	## @param cpuTempProvider: CPU package temperature reader.
	## @param cpuFreqProvider: Live CPU frequency reader.
	## @param settingsStore: Activity settings persistence port.
	## @param hardwareInfo: Static host CPU/GPU/OS metadata.
	## @param refreshMs: Active polling interval in milliseconds.
	replace Function is init(
		ICoreCpuProvider is coreCpuProvider,
		IMemoryProvider is memoryProvider,
		IGpuProvider is gpuProvider,
		ICpuTempProvider is cpuTempProvider,
		ICpuFreqProvider is cpuFreqProvider,
		IActivitySettingsStore is settingsStore,
		HardwareInfo is hardwareInfo: (),
		Int is refreshMs: 1000
	){
		:coreCpuProvider: coreCpuProvider;
		:memoryProvider: memoryProvider;
		:gpuProvider: gpuProvider;
		:cpuTempProvider: cpuTempProvider;
		:cpuFreqProvider: cpuFreqProvider;
		:hardwareInfo: hardwareInfo;
		:settingsStore: settingsStore;
		:refreshMs: if({ refreshMs > 0 }, { refreshMs }, { 1000 });
		local Int is savedWin: settingsStore:loadChartWindowSec();
		if { savedWin >= 5 && savedWin <= 3600 } then {
			windowSec: savedWin;
			windowLabelEm:emit(value: "{{savedWin}}s");
			windowInputEm:emit(value: "{{savedWin}}");
		}
		showCoreBarsEm:emit(value: settingsStore:loadShowCoreBars());
		showCpuTempEm:emit(value: settingsStore:loadShowCpuTemp());
		centerTempEm:emit(value: showCpuTempEm:current() && !showCoreBarsEm:current());
		tempUnitF: settingsStore:loadTempUnitF();
		showSwapEm:emit(value: settingsStore:loadShowSwap());
		if { hardwareInfo:osName:length() > 0 } then {
			summaryEm:emit(value: hardwareInfo:osName);
		}
		if { hardwareInfo:gpuModel:length() > 0 } then {
			gpuUsageTitleEm:emit(value: "{{MonitorLabels:GPU_USAGE}} · {{hardwareInfo:gpuModel}}");
		}
		applySnapshot(snap: coreCpuProvider:sample());
		applyMemorySnapshot(snap: memoryProvider:sample());
		applyGpuSnapshot(snap: gpuProvider:sample());
		applyCpuTempSnapshot(tempC: cpuTempProvider:sampleC());
		applyCpuFreqSnapshot(mhz: cpuFreqProvider:sampleMhz());
	}

	## Updates the active refresh interval used to size the sample history window.
	##
	## @param ms: New refresh interval in milliseconds (ignored when `<= 0`).
	Function is setRefreshMs(Int is ms){
		if { ms <= 0 } then { return; }
		refreshMs: ms;
		trimHistories();
		publishCharts();
	}

	local Function of Int is sampleCap(){
		local Int is cap: (windowSec * 1000) / refreshMs;
		if { cap < 5 } then { return 5; }
		if { cap > 600 } then { return 600; }
		return cap;
	}

	local Function is trimArray(Array of Float is arr, Int is cap){
		while { arr:length() > cap } {
			arr:removeAt(index: 0);
		}
	}

	local Function of Array of Float is copyArray(Array of Float is src){
		local Array of Float is out: Array();
		times src:length() { (Int is i)
			out:add(item: src:get(index: i, default: 0.0));
		}
		return out;
	}

	local Function is trimHistories(){
		local Int is cap: sampleCap();
		times histories:length() { (Int is c)
			trimArray(arr: histories:get(index: c, default: Array()), cap: cap);
		}
		trimArray(arr: memUsedHist, cap: cap);
		trimArray(arr: memBuffersHist, cap: cap);
		trimArray(arr: memCachedHist, cap: cap);
		trimArray(arr: gpuUsageHist, cap: cap);
		trimArray(arr: gpuMemHist, cap: cap);
	}

	local Function is publishCpuCharts(){
		local Int is n: histories:length();
		local Float is maxY: if({ n > 1 }, { (n as Float) * 100.0 }, { 100.0 });
		maxStackedYEm:emit(value: maxY);

		local [ChartSeries] is seriesOut: [];
		times n { (Int is c)
			seriesOut:push(item: ChartSeries(
				name: "{{MonitorLabels:CPU}} {{c}}",
				values: copyArray(src: histories:get(index: c, default: Array())),
				color: ChartViewport:paletteAt(idx: c),
				fillAlpha: 44,
				strokeWidthPt: 1.8
			));
		}
		cpuSeriesEm:emit(value: seriesOut);

		local [Float] is barsOut: [];
		times currentVals:length() { (Int is c)
			barsOut:push(item: currentVals:get(index: c, default: 0.0));
		}
		cpuCoreBarsEm:emit(value: barsOut);

		local String is cpuLbl: if({ hardwareInfo:cpuModel:length() > 0 }, {
			"{{hardwareInfo:cpuModel}} ({{n}} cores)"
		}, {
			"{{MonitorLabels:CPU_USAGE}} ({{n}} cores)"
		});
		if { cpuTitleEm:current() != cpuLbl } then {
			cpuTitleEm:emit(value: cpuLbl);
		}
	}

	local Function is publishMemoryCharts(){
		local [ChartSeries] is memOut: [];
		if { memUsedHist:length() > 0 } then {
			memOut:push(item: ChartSeries(name: MonitorLabels:USED, values: copyArray(src: memUsedHist), color: ChartColor:PASSIVE, fillAlpha: 77, strokeWidthPt: 1.6));
			memOut:push(item: ChartSeries(
				name: MonitorLabels:BUFFERS,
				values: copyArray(src: memBuffersHist),
				color: ChartColor:ALERT,
				fillAlpha: 77,
				strokeWidthPt: 1.6
			));
			memOut:push(item: ChartSeries(
				name: MonitorLabels:CACHED,
				values: copyArray(src: memCachedHist),
				color: ChartColor:POSITIVE,
				fillAlpha: 77,
				strokeWidthPt: 1.6
			));
		}
		memSeriesEm:emit(value: memOut);
	}

	local Function is publishGpuCharts(){
		local [ChartSeries] is gpuUOut: [];
		if { gpuPresent && gpuUsageHist:length() > 0 } then {
			gpuUOut:push(item: ChartSeries(name: MonitorLabels:GPU, values: copyArray(src: gpuUsageHist), color: ChartColor:MUTED, fillAlpha: 77, strokeWidthPt: 1.6));
		}
		gpuUsageSeriesEm:emit(value: gpuUOut);

		local [ChartSeries] is gpuMOut: [];
		if { gpuPresent && gpuHasVram && gpuMemHist:length() > 0 } then {
			gpuMOut:push(item: ChartSeries(name: MonitorLabels:VRAM, values: copyArray(src: gpuMemHist), color: ChartColor:MUTED, fillAlpha: 77, strokeWidthPt: 1.6));
		}
		gpuMemSeriesEm:emit(value: gpuMOut);
	}

	local Function is publishCharts(){
		publishCpuCharts();
		publishMemoryCharts();
		publishGpuCharts();
	}

	## Updates per-core rolling histories and emits fresh immutable chart snapshots from [snap].
	##
	## @param snap: Latest per-core cumulative CPU tick snapshot.
	Function is applySnapshot(CoreCpuSnapshot is snap){
		local Int is n: snap:coreTotals:length();
		if { n == 0 } then { return; }
		while { histories:length() < n } {
			histories:push(item: Array());
		}
		while { histories:length() > n } {
			histories:pop();
		}
		while { currentVals:length() < n } {
			currentVals:add(item: 0.0);
		}
		while { currentVals:length() > n } {
			currentVals:removeAt(index: currentVals:length() - 1);
		}
		local Int is cap: sampleCap();
		times n { (Int is c)
			local Int is tot: snap:coreTotals:get(index: c, default: 0);
			local Int is idl: snap:coreIdles:get(index: c, default: 0);
			local Float is pct: 0.0;
			if { c < prevTotals:length() } then {
				local Int is dTot: tot - prevTotals:get(index: c, default: tot);
				local Int is dIdl: idl - prevIdles:get(index: c, default: idl);
				if { dTot > 0 } then {
					local Int is busy: dTot - dIdl;
					if { busy < 0 } then { busy: 0; }
					pct: ((busy as Float) * 100.0) / (dTot as Float);
					if { pct > 100.0 } then { pct: 100.0; }
				}
			}
			currentVals:set(index: c, item: pct);
			local Array of Float is h: histories:get(index: c, default: Array());
			h:add(item: pct);
			while { h:length() > cap } {
				h:removeAt(index: 0);
			}
		}
		prevTotals: snap:coreTotals;
		prevIdles: snap:coreIdles;
		publishCpuCharts();
	}

	## Updates stacked memory rolling histories in GB from [snap].
	##
	## @param snap: Latest host RAM usage counters.
	Function is applyMemorySnapshot(MemoryStats is snap){
		if { snap:totalKb <= 0 } then { return; }
		local Float is totGb: (snap:totalKb as Float) / 1048576.0;
		if { totGb < 1.0 } then { totGb: 1.0; }
		if { memMaxGbEm:current() != totGb } then {
			memMaxGbEm:emit(value: totGb);
		}
		local String is memLbl: "{{MonitorLabels:MEMORY}} · {{FormatUtil:formatGbFromKb(kb: snap:totalKb)}}";
		if { memTitleEm:current() != memLbl } then {
			memTitleEm:emit(value: memLbl);
		}
		local Int is usedKb: snap:totalKb - snap:freeKb - snap:buffersKb - snap:cachedKb;
		if { usedKb < 0 } then { usedKb: 0; }
		local Float is usedGb: (usedKb as Float) / 1048576.0;
		local Float is bufGb: (snap:buffersKb as Float) / 1048576.0;
		local Float is cacheGb: (snap:cachedKb as Float) / 1048576.0;
		local Int is cap: sampleCap();
		memUsedHist:add(item: usedGb);
		memBuffersHist:add(item: bufGb);
		memCachedHist:add(item: cacheGb);
		trimArray(arr: memUsedHist, cap: cap);
		trimArray(arr: memBuffersHist, cap: cap);
		trimArray(arr: memCachedHist, cap: cap);
		local Int is swapTot: snap:swapTotalKb;
		local Int is swapUsed: swapTot - snap:swapFreeKb;
		if { swapUsed < 0 } then { swapUsed: 0; }
		local Float is swapPct: if { swapTot > 0 } then { ((swapUsed as Float) * 100.0) / (swapTot as Float) } else { 0.0 };
		if { swapPct > 100.0 } then { swapPct: 100.0; }
		swapUsedPctEm:emit(value: swapPct);
		swapUsedLblEm:emit(value: FormatUtil:formatGbFromKb(kb: swapUsed));
		swapTotalLblEm:emit(value: FormatUtil:formatGbCompactFromKb(kb: swapTot));
		publishMemoryCharts();
	}

	## Updates GPU utilization and VRAM rolling histories from [snap].
	##
	## @param snap: Latest host GPU counters (`present == false` clears GPU charts).
	Function is applyGpuSnapshot(GpuStats is snap){
		if { !snap:present } then {
			gpuPresent: false;
			gpuHasVram: false;
			publishGpuCharts();
			return;
		}
		gpuPresent: true;
		local Int is cap: sampleCap();
		local Float is u: snap:usagePct;
		if { u < 0.0 } then { u: 0.0; }
		if { u > 100.0 } then { u: 100.0; }
		gpuUsageHist:add(item: u);
		trimArray(arr: gpuUsageHist, cap: cap);
		if { snap:vramTotalBytes > 0 } then {
			gpuHasVram: true;
			local Float is totGb: (snap:vramTotalBytes as Float) / 1073741824.0;
			if { totGb < 1.0 } then { totGb: 1.0; }
			if { gpuMemMaxGbEm:current() != totGb } then {
				gpuMemMaxGbEm:emit(value: totGb);
			}
			local String is vramSize: FormatUtil:formatGbFromKb(kb: snap:vramTotalBytes / 1024);
			local String is vramTitle: "{{MonitorLabels:GPU_MEMORY}} · {{vramSize}}";
			if { gpuMemTitleEm:current() != vramTitle } then {
				gpuMemTitleEm:emit(value: vramTitle);
			}
			local Float is usedGb: (snap:vramUsedBytes as Float) / 1073741824.0;
			if { usedGb < 0.0 } then { usedGb: 0.0; }
			if { usedGb > totGb } then { usedGb: totGb; }
			gpuMemHist:add(item: usedGb);
			trimArray(arr: gpuMemHist, cap: cap);
		} else {
			gpuHasVram: false;
		}
		publishGpuCharts();
	}

	replace Function of TextEmitter is cpuWindowLabel(){ windowLabelEm }
	replace Function of TextEmitter is cpuWindowInput(){ windowInputEm }
	replace Function of BoolEmitter is cpuPopoverOpen(){ popoverOpenEm }
	local Function is emitTempLabel(){
		if { lastTempC < 0.0 } then {
			local String is emptyLbl: if({ tempUnitF }, { '--.-°F' }, { '--.-°C' });
			if { cpuTempLabelEm:current() != emptyLbl } then { cpuTempLabelEm:emit(value: emptyLbl); }
			return;
		}
		local Float is shown: if({ tempUnitF }, { lastTempC * 1.8 + 32.0 }, { lastTempC });
		local Int is tenths: ((shown * 10.0) + 0.5) as Int;
		local String is unit: if({ tempUnitF }, { '°F' }, { '°C' });
		local String is lbl: "{{FormatUtil:formatTenths(tenths: tenths)}}{{unit}}";
		if { cpuTempLabelEm:current() != lbl } then { cpuTempLabelEm:emit(value: lbl); }
	}

	## Updates the CPU package temperature gauge from [tempC] (°C, or `< 0` when unavailable).
	##
	## @param tempC: Package temperature in degrees Celsius (`< 0.0` indicates unavailable).
	Function is applyCpuTempSnapshot(Float is tempC){
		lastTempC: tempC;
		local Float is gaugeC: if({ tempC < 0.0 }, { 0.0 }, { tempC });
		if { cpuTempCEm:current() != gaugeC } then {
			cpuTempCEm:emit(value: gaugeC);
		}
		emitTempLabel();
	}

	## Updates the temperature gauge bottom label with formatted CPU frequency ([mhz], or `'Temperature'` if `< 0`).
	##
	## @param mhz: Live CPU frequency in MHz (`<= 0` falls back to `'Temperature'`).
	Function is applyCpuFreqSnapshot(Int is mhz){
		local String is lbl: MonitorLabels:TEMPERATURE;
		if { mhz > 0 } then {
			local Int is hundredths: (mhz + 5) / 10;
			local Int is whole: hundredths / 100;
			local Int is frac: hundredths % 100;
			local String is fracStr: if({ frac < 10 }, { "0{{frac}}" }, { "{{frac}}" });
			lbl: "{{whole}}.{{fracStr}} GHz";
		}
		if { cpuFreqLabelEm:current() != lbl } then { cpuFreqLabelEm:emit(value: lbl); }
	}

	replace Function of BoolEmitter is showCoreBars(){ showCoreBarsEm }
	replace Function of BoolEmitter is showCpuTemp(){ showCpuTempEm }
	replace Function of BoolEmitter is centerTempGauge(){ centerTempEm }
	replace Function of FloatEmitter is cpuTempC(){ cpuTempCEm }
	replace Function of TextEmitter is cpuTempLabel(){ cpuTempLabelEm }
	replace Function of TextEmitter is cpuFreqLabel(){ cpuFreqLabelEm }
	replace Function of BoolEmitter is showSwap(){ showSwapEm }
	replace Function of FloatEmitter is swapUsedPct(){ swapUsedPctEm }
	replace Function of TextEmitter is swapUsedLabel(){ swapUsedLblEm }
	replace Function of TextEmitter is swapTotalLabel(){ swapTotalLblEm }
	replace Function of ListEmitter of ChartSeries is cpuSeries(){ cpuSeriesEm }
	replace Function of ListEmitter of Float is cpuCoreBars(){ cpuCoreBarsEm }
	replace Function of ListEmitter of ChartSeries is memorySeries(){ memSeriesEm }
	replace Function of ListEmitter of ChartSeries is gpuUsageSeries(){ gpuUsageSeriesEm }
	replace Function of ListEmitter of ChartSeries is gpuMemorySeries(){ gpuMemSeriesEm }
	replace Function of FloatEmitter is maxStackedY(){ maxStackedYEm }
	replace Function of Int is maxSamples(){ sampleCap() }
	replace Function of TextEmitter is cpuSummary(){ summaryEm }
	replace Function of TextEmitter is cpuTitle(){ cpuTitleEm }
	replace Function of TextEmitter is memoryTitle(){ memTitleEm }
	replace Function of FloatEmitter is memoryMaxGb(){ memMaxGbEm }
	replace Function of TextEmitter is gpuUsageTitle(){ gpuUsageTitleEm }
	replace Function of TextEmitter is gpuMemoryTitle(){ gpuMemTitleEm }
	replace Function of FloatEmitter is gpuMemoryMaxGb(){ gpuMemMaxGbEm }
	replace Function of String is coreBarsIcon(){ MonitorIcons:load(path: MonitorIcons:CORE_BARS) }
	replace Function of String is flameIcon(){ MonitorIcons:load(path: MonitorIcons:FLAME) }
	replace Function of String is swapIcon(){ MonitorIcons:load(path: MonitorIcons:SWAP) }

	replace Function is toggleWindowPopover(){
		local Boolean is next: !popoverOpenEm:current();
		if { next } then {
			windowInputEm:emit(value: "{{windowSec}}");
		}
		popoverOpenEm:emit(value: next);
	}

	replace Function is closeWindowPopover(){
		popoverOpenEm:emit(value: false);
	}

	replace Function is applyPendingWindowSeconds(){
		applyWindowSeconds(raw: windowInputEm:current());
	}

	replace Function is onWindowInputChange(String is raw){
		windowInputEm:emit(value: raw);
	}

	replace Function is applyWindowSeconds(String is raw){
		local Int is parsed: FormatUtil:parsePositiveInt(raw: raw:trim());
		if { parsed > 0 } then {
			if { parsed < 5 } then { parsed: 5; }
			if { parsed > 3600 } then { parsed: 3600; }
			windowSec: parsed;
			windowLabelEm:emit(value: "{{parsed}}s");
			windowInputEm:emit(value: "{{parsed}}");
			settingsStore:saveChartWindowSec(seconds: parsed);
			trimHistories();
			publishCharts();
		}
		popoverOpenEm:emit(value: false);
	}

	replace Function is toggleCoreBars(){
		local Boolean is next: !showCoreBarsEm:current();
		showCoreBarsEm:emit(value: next);
		centerTempEm:emit(value: showCpuTempEm:current() && !next);
		settingsStore:saveShowCoreBars(shown: next);
	}

	replace Function is toggleCpuTemp(){
		local Boolean is next: !showCpuTempEm:current();
		showCpuTempEm:emit(value: next);
		centerTempEm:emit(value: next && !showCoreBarsEm:current());
		settingsStore:saveShowCpuTemp(shown: next);
	}

	replace Function is toggleTempUnit(){
		tempUnitF: !tempUnitF;
		settingsStore:saveTempUnitF(useF: tempUnitF);
		emitTempLabel();
	}

	replace Function is toggleSwap(){
		local Boolean is next: !showSwapEm:current();
		showSwapEm:emit(value: next);
		settingsStore:saveShowSwap(shown: next);
	}
}
