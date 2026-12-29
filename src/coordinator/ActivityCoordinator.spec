#! Package specLangSpectate:coordinator
#! Coordinator managing per-core CPU, memory, swap, GPU, and temperature telemetry.

## Implementation of [IActivityCoordinator] and [IRefreshListener].
Class of IActivityCoordinator, IRefreshListener is ActivityCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, FloatEmitter, ListEmitter, TextEmitter]],
		['base', 'struct', Array],
		['base', 'sys', [GpuStats, HardwareInfo, MemoryStats]],
		['specLangSpectate', 'coordinator', 'interfaces', [
			IActivityCoordinator, IActivitySettingsStore, ICoreCpuProvider, ICpuFreqProvider,
			ICpuTempProvider, IGpuProvider, IHardwareInfoProvider, IIconProvider, IMemoryProvider, IRefreshListener
		]],
		['specLangSpectate', 'model', [ChartSeriesData, ChartSeriesRole, CoreCpuSnapshot]],
		['specLangSpectate', 'util', [FormatUtil, MetricMath, MonitorIcons, MonitorLabels]]
	];

	local ICoreCpuProvider is coreCpuProvider;
	local IMemoryProvider is memoryProvider;
	local IGpuProvider is gpuProvider;
	local ICpuTempProvider is cpuTempProvider;
	local ICpuFreqProvider is cpuFreqProvider;
	local IActivitySettingsStore is settingsStore;
	local IIconProvider is icons;
	local HardwareInfo is hardwareInfo: ();
	local Int is windowSec: 30;
	local Int is refreshMs: 1000;

	replace TextEmitter is cpuWindowLabel: (initial: '30s');
	replace TextEmitter is cpuWindowInput: (initial: '30');
	replace BoolEmitter is cpuPopoverOpen: (initial: false);
	replace BoolEmitter is showCoreBars: (initial: false);
	replace BoolEmitter is showCpuTemp: (initial: false);
	replace BoolEmitter is centerTempGauge: showCpuTemp:and(other: showCoreBars:not());
	replace FloatEmitter is cpuTempC: (initial: 0.0);
	replace TextEmitter is cpuTempLabel: (initial: '--.-°C');
	replace TextEmitter is cpuFreqLabel: (initial: MonitorLabels:TEMPERATURE);
	replace FloatEmitter is gpuTempC: (initial: 0.0);
	replace TextEmitter is gpuTempLabel: (initial: '--.-°C');
	replace TextEmitter is gpuFreqLabel: (initial: MonitorLabels:TEMPERATURE);
	replace BoolEmitter is showSwap: (initial: false);
	replace FloatEmitter is swapUsedPct: (initial: 0.0);
	replace TextEmitter is swapUsedLabel: (initial: '0.0 GB');
	replace TextEmitter is swapTotalLabel: (initial: '0 GB');
	local Boolean is tempUnitF: false;
	local Float is lastTempC: -1.0;
	local Float is lastGpuTempC: -1.0;
	replace ListEmitter of ChartSeriesData is cpuSeries: ();
	replace ListEmitter of Float is cpuCoreBars: ();
	replace ListEmitter of ChartSeriesData is memorySeries: ();
	replace ListEmitter of ChartSeriesData is gpuUsageSeries: ();
	replace ListEmitter of ChartSeriesData is gpuMemorySeries: ();
	replace FloatEmitter is maxStackedY: (initial: 100.0);
	replace FloatEmitter is memoryMaxGb: (initial: 1.0);
	replace FloatEmitter is gpuMemoryMaxGb: (initial: 1.0);
	replace TextEmitter is cpuSummary: (initial: '');
	replace TextEmitter is cpuTitle: (initial: MonitorLabels:CPU_USAGE);
	replace TextEmitter is memoryTitle: (initial: MonitorLabels:MEMORY);
	replace TextEmitter is gpuTitle: (initial: MonitorLabels:GPU);
	replace TextEmitter is gpuUsageTitle: (initial: MonitorLabels:GPU_USAGE);
	replace TextEmitter is gpuMemoryTitle: (initial: MonitorLabels:GPU_MEMORY);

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

	## Initializes [ActivityCoordinator] with telemetry providers, settings, hardware port, and icons.
	replace Function is init(
		ICoreCpuProvider is coreCpuProvider,
		IMemoryProvider is memoryProvider,
		IGpuProvider is gpuProvider,
		ICpuTempProvider is cpuTempProvider,
		ICpuFreqProvider is cpuFreqProvider,
		IActivitySettingsStore is settingsStore,
		IHardwareInfoProvider is hardwareProvider,
		IIconProvider is icons,
		Int is refreshMs: 1000
	){
		:coreCpuProvider: coreCpuProvider;
		:memoryProvider: memoryProvider;
		:gpuProvider: gpuProvider;
		:cpuTempProvider: cpuTempProvider;
		:cpuFreqProvider: cpuFreqProvider;
		:settingsStore: settingsStore;
		:icons: icons;
		hardwareInfo: hardwareProvider:hardwareInfo();
		:refreshMs: if({ refreshMs > 0 }, { refreshMs }, { 1000 });
		local Int is savedWin: settingsStore:loadChartWindowSec();
		if { savedWin >= 5 && savedWin <= 3600 } then {
			windowSec: savedWin;
			cpuWindowLabel:emit(value: "{{savedWin}}s");
			cpuWindowInput:emit(value: "{{savedWin}}");
		}
		showCoreBars:emit(value: settingsStore:loadShowCoreBars());
		showCpuTemp:emit(value: settingsStore:loadShowCpuTemp());
		tempUnitF: settingsStore:loadTempUnitF();
		showSwap:emit(value: settingsStore:loadShowSwap());
		if { hardwareInfo:osName:length() > 0 } then { cpuSummary:emit(value: hardwareInfo:osName); }
		if { hardwareInfo:gpuModel:length() > 0 } then {
			gpuTitle:emit(value: hardwareInfo:gpuModel);
		}
		applySnapshot(snap: coreCpuProvider:sample());
		applyMemorySnapshot(snap: memoryProvider:sample());
		applyGpuSnapshot(snap: gpuProvider:sample());
		applyCpuTempSnapshot(tempC: cpuTempProvider:sampleC());
		applyCpuFreqSnapshot(mhz: cpuFreqProvider:sampleMhz());
	}

	## Updates the active refresh interval used to size the sample history window.
	replace Function is onRefreshMsChanged(Int is ms){
		setRefreshMs(ms: ms);
	}

	## Updates the active refresh interval used to size the sample history window.
	Function is setRefreshMs(Int is ms){
		if { ms <= 0 } then { return; }
		refreshMs: ms;
		trimHistories();
		publishCharts();
	}

	local Function of Int is sampleCap(){
		return MetricMath:sampleCap(windowSec: windowSec, refreshMs: refreshMs, minCap: 5, maxCap: 600);
	}

	local Function is trimHistories(){
		local Int is cap: sampleCap();
		times histories:length() { (Int is c)
			MetricMath:trimFloatHist(arr: histories:get(index: c, default: Array()), cap: cap);
		}
		MetricMath:trimFloatHist(arr: memUsedHist, cap: cap);
		MetricMath:trimFloatHist(arr: memBuffersHist, cap: cap);
		MetricMath:trimFloatHist(arr: memCachedHist, cap: cap);
		MetricMath:trimFloatHist(arr: gpuUsageHist, cap: cap);
		MetricMath:trimFloatHist(arr: gpuMemHist, cap: cap);
	}

	local Function is publishCpuCharts(){
		local Int is n: histories:length();
		maxStackedY:emit(value: if({ n > 1 }, { (n as Float) * 100.0 }, { 100.0 }));
		local [ChartSeriesData] is seriesOut: [];
		times n { (Int is c)
			seriesOut:push(item: ChartSeriesData(
				name: "{{MonitorLabels:CPU}} {{c}}",
				values: MetricMath:copyFloatHist(src: histories:get(index: c, default: Array())),
				role: ChartSeriesRole:CPU_CORE
			));
		}
		cpuSeries:emit(value: seriesOut);

		local [Float] is barsOut: [];
		times currentVals:length() { (Int is c)
			barsOut:push(item: currentVals:get(index: c, default: 0.0));
		}
		cpuCoreBars:emit(value: barsOut);

		local String is cpuLbl: if({ hardwareInfo:cpuModel:length() > 0 }, {
			"{{hardwareInfo:cpuModel}} ({{n}} cores)"
		}, {
			"{{MonitorLabels:CPU_USAGE}} ({{n}} cores)"
		});
		if { cpuTitle:current() != cpuLbl } then { cpuTitle:emit(value: cpuLbl); }
	}

	local Function is publishMemoryCharts(){
		local [ChartSeriesData] is memOut: [];
		if { memUsedHist:length() > 0 } then {
			memOut:push(item: ChartSeriesData(name: MonitorLabels:USED, values: MetricMath:copyFloatHist(src: memUsedHist), role: ChartSeriesRole:MEM_USED));
			memOut:push(item: ChartSeriesData(name: MonitorLabels:BUFFERS, values: MetricMath:copyFloatHist(src: memBuffersHist), role: ChartSeriesRole:MEM_BUFFERS));
			memOut:push(item: ChartSeriesData(name: MonitorLabels:CACHED, values: MetricMath:copyFloatHist(src: memCachedHist), role: ChartSeriesRole:MEM_CACHED));
		}
		memorySeries:emit(value: memOut);
	}

	local Function is publishGpuCharts(){
		local [ChartSeriesData] is gpuUOut: [];
		if { gpuPresent && gpuUsageHist:length() > 0 } then {
			gpuUOut:push(item: ChartSeriesData(name: MonitorLabels:GPU, values: MetricMath:copyFloatHist(src: gpuUsageHist), role: ChartSeriesRole:GPU_USAGE));
		}
		gpuUsageSeries:emit(value: gpuUOut);

		local [ChartSeriesData] is gpuMOut: [];
		if { gpuPresent && gpuHasVram && gpuMemHist:length() > 0 } then {
			gpuMOut:push(item: ChartSeriesData(name: MonitorLabels:VRAM, values: MetricMath:copyFloatHist(src: gpuMemHist), role: ChartSeriesRole:GPU_MEM));
		}
		gpuMemorySeries:emit(value: gpuMOut);
	}

	local Function is publishCharts(){
		publishCpuCharts();
		publishMemoryCharts();
		publishGpuCharts();
	}

	## Updates per-core rolling histories from [snap].
	Function is applySnapshot(CoreCpuSnapshot is snap){
		local Array of Int is totals: snap:coreTotals();
		local Array of Int is idles: snap:coreIdles();
		local Int is n: totals:length();
		if { n == 0 } then { return; }
		while { histories:length() < n } { histories:push(item: Array()); }
		while { histories:length() > n } { histories:pop(); }
		while { currentVals:length() < n } { currentVals:add(item: 0.0); }
		while { currentVals:length() > n } { currentVals:removeAt(index: currentVals:length() - 1); }
		local Int is cap: sampleCap();
		times n { (Int is c)
			local Int is tot: totals:get(index: c, default: 0);
			local Int is idl: idles:get(index: c, default: 0);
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
			MetricMath:trimFloatHist(arr: h, cap: cap);
		}
		prevTotals: totals;
		prevIdles: idles;
		publishCpuCharts();
	}

	## Updates stacked memory rolling histories in GB and Swap gauge state from [snap].
	Function is applyMemorySnapshot(MemoryStats is snap){
		if { snap:totalKb <= 0 } then { return; }
		local Float is totGb: (snap:totalKb as Float) / 1048576.0;
		if { totGb < 1.0 } then { totGb: 1.0; }
		if { memoryMaxGb:current() != totGb } then { memoryMaxGb:emit(value: totGb); }
		local String is memLbl: "{{MonitorLabels:MEMORY}} · {{FormatUtil:formatGbFromKb(kb: snap:totalKb)}}";
		if { memoryTitle:current() != memLbl } then { memoryTitle:emit(value: memLbl); }
		local Int is usedKb: snap:totalKb - snap:freeKb - snap:buffersKb - snap:cachedKb;
		if { usedKb < 0 } then { usedKb: 0; }
		local Int is cap: sampleCap();
		memUsedHist:add(item: (usedKb as Float) / 1048576.0);
		memBuffersHist:add(item: (snap:buffersKb as Float) / 1048576.0);
		memCachedHist:add(item: (snap:cachedKb as Float) / 1048576.0);
		MetricMath:trimFloatHist(arr: memUsedHist, cap: cap);
		MetricMath:trimFloatHist(arr: memBuffersHist, cap: cap);
		MetricMath:trimFloatHist(arr: memCachedHist, cap: cap);

		local Int is swapTot: snap:swapTotalKb;
		local Int is swapUsed: swapTot - snap:swapFreeKb;
		if { swapUsed < 0 } then { swapUsed: 0; }
		local Float is swapPct: if { swapTot > 0 } then { ((swapUsed as Float) * 100.0) / (swapTot as Float) } else { 0.0 };
		if { swapPct > 100.0 } then { swapPct: 100.0; }
		swapUsedPct:emit(value: swapPct);
		swapUsedLabel:emit(value: FormatUtil:formatGbFromKb(kb: swapUsed));
		swapTotalLabel:emit(value: FormatUtil:formatGbCompactFromKb(kb: swapTot));
		publishMemoryCharts();
	}

	## Updates GPU utilization, VRAM, temperature, and clock rolling histories from [snap].
	Function is applyGpuSnapshot(GpuStats is snap){
		if { !snap:present } then {
			gpuPresent: false;
			gpuHasVram: false;
			lastGpuTempC: -1.0;
			if { gpuTempC:current() != 0.0 } then { gpuTempC:emit(value: 0.0); }
			emitTempLabel(tempC: lastGpuTempC, target: gpuTempLabel);
			if { gpuFreqLabel:current() != MonitorLabels:TEMPERATURE } then { gpuFreqLabel:emit(value: MonitorLabels:TEMPERATURE); }
			publishGpuCharts();
			return;
		}
		gpuPresent: true;
		local Int is cap: sampleCap();
		local Float is u: snap:usagePct;
		if { u < 0.0 } then { u: 0.0; }
		if { u > 100.0 } then { u: 100.0; }
		gpuUsageHist:add(item: u);
		MetricMath:trimFloatHist(arr: gpuUsageHist, cap: cap);
		if { snap:vramTotalBytes > 0 } then {
			gpuHasVram: true;
			local Float is totGb: (snap:vramTotalBytes as Float) / 1073741824.0;
			if { totGb < 1.0 } then { totGb: 1.0; }
			if { gpuMemoryMaxGb:current() != totGb } then { gpuMemoryMaxGb:emit(value: totGb); }
			local String is vramTitle: "{{MonitorLabels:GPU_MEMORY}} · {{FormatUtil:formatGbFromKb(kb: snap:vramTotalBytes / 1024)}}";
			if { gpuMemoryTitle:current() != vramTitle } then { gpuMemoryTitle:emit(value: vramTitle); }
			local Float is usedGb: (snap:vramUsedBytes as Float) / 1073741824.0;
			if { usedGb < 0.0 } then { usedGb: 0.0; }
			if { usedGb > totGb } then { usedGb: totGb; }
			gpuMemHist:add(item: usedGb);
			MetricMath:trimFloatHist(arr: gpuMemHist, cap: cap);
		} else {
			gpuHasVram: false;
		}
		lastGpuTempC: snap:tempC;
		local Float is gTempGauge: if({ snap:tempC < 0.0 }, { 0.0 }, { snap:tempC });
		if { gpuTempC:current() != gTempGauge } then { gpuTempC:emit(value: gTempGauge); }
		emitTempLabel(tempC: lastGpuTempC, target: gpuTempLabel);
		local String is gFreqLbl: FormatUtil:formatFreqGhz(mhz: snap:clockMhz, fallback: MonitorLabels:TEMPERATURE);
		if { gpuFreqLabel:current() != gFreqLbl } then { gpuFreqLabel:emit(value: gFreqLbl); }
		publishGpuCharts();
	}

	local Function is emitTempLabel(Float is tempC, TextEmitter is target){
		local String is lbl: if { tempC < 0.0 } then {
			if({ tempUnitF }, { '--.-°F' }, { '--.-°C' })
		} else {
			FormatUtil:formatTemp(tempC: tempC, useFahrenheit: tempUnitF)
		};
		if { target:current() != lbl } then { target:emit(value: lbl); }
	}

	## Updates the CPU package temperature gauge from [tempC].
	Function is applyCpuTempSnapshot(Float is tempC){
		lastTempC: tempC;
		local Float is gaugeC: if({ tempC < 0.0 }, { 0.0 }, { tempC });
		if { cpuTempC:current() != gaugeC } then { cpuTempC:emit(value: gaugeC); }
		emitTempLabel(tempC: lastTempC, target: cpuTempLabel);
	}

	## Updates the temperature gauge bottom label with formatted CPU frequency ([mhz]).
	Function is applyCpuFreqSnapshot(Int is mhz){
		local String is lbl: FormatUtil:formatFreqGhz(mhz: mhz, fallback: MonitorLabels:TEMPERATURE);
		if { cpuFreqLabel:current() != lbl } then { cpuFreqLabel:emit(value: lbl); }
	}

	replace Function of String is coreBarsIcon(){ icons:icon(path: MonitorIcons:CORE_BARS) }
	replace Function of String is flameIcon(){ icons:icon(path: MonitorIcons:FLAME) }
	replace Function of String is swapIcon(){ icons:icon(path: MonitorIcons:SWAP) }

	replace Function is toggleWindowPopover(){
		local Boolean is next: !cpuPopoverOpen:current();
		if { next } then { cpuWindowInput:emit(value: "{{windowSec}}"); }
		cpuPopoverOpen:emit(value: next);
	}

	replace Function is closeWindowPopover(){ cpuPopoverOpen:emit(value: false); }
	replace Function is applyPendingWindowSeconds(){ applyWindowSeconds(raw: cpuWindowInput:current()); }
	replace Function is onWindowInputChange(String is raw){ cpuWindowInput:emit(value: raw); }

	replace Function is applyWindowSeconds(String is raw){
		local Int is parsed: FormatUtil:parsePositiveInt(raw: raw);
		if { parsed > 0 } then {
			if { parsed < 5 } then { parsed: 5; }
			if { parsed > 3600 } then { parsed: 3600; }
			windowSec: parsed;
			cpuWindowLabel:emit(value: "{{parsed}}s");
			cpuWindowInput:emit(value: "{{parsed}}");
			settingsStore:saveChartWindowSec(seconds: parsed);
			trimHistories();
			publishCharts();
		}
		cpuPopoverOpen:emit(value: false);
	}

	replace Function is toggleCoreBars(){
		local Boolean is next: !showCoreBars:current();
		showCoreBars:emit(value: next);
		settingsStore:saveShowCoreBars(shown: next);
	}

	replace Function is toggleCpuTemp(){
		local Boolean is next: !showCpuTemp:current();
		showCpuTemp:emit(value: next);
		settingsStore:saveShowCpuTemp(shown: next);
	}

	replace Function is toggleTempUnit(){
		tempUnitF: !tempUnitF;
		settingsStore:saveTempUnitF(useF: tempUnitF);
		emitTempLabel(tempC: lastTempC, target: cpuTempLabel);
		emitTempLabel(tempC: lastGpuTempC, target: gpuTempLabel);
	}

	replace Function is toggleSwap(){
		local Boolean is next: !showSwap:current();
		showSwap:emit(value: next);
		settingsStore:saveShowSwap(shown: next);
	}
}
