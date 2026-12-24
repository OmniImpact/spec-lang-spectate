#! Package specLangSpectate:coordinator
#! Per-process mini-monitor coordinator implementing [IMiniMonitorCoordinator].

## Tracks rolling CPU, Memory, GPU, and I/O mini-charts and Manage metadata for one PID.
Class of IMiniMonitorCoordinator is MiniMonitorCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'chart', [ChartColor, ChartSeries]],
		['base', 'signal', [BoolEmitter, FloatEmitter, IntEmitter, ListEmitter, StringListEmitter, TextEmitter]],
		['base', 'struct', Array],
		['base', 'sys', [ProcessAction, as Time()]],
		['specLangSpectate', 'coordinator', 'interfaces', [IMiniMonitorCoordinator, IProcessProvider]],
		['specLangSpectate', 'model', ProcessDetailSnapshot],
		['specLangSpectate', 'util', [FormatUtil, MonitorIcons, MonitorLabels]]
	];

	local Int is targetPid: 0;
	local String is targetName: '';
	local IProcessProvider is provider;
	local Int is coreCount: 1;
	local Int is windowSec: 30;
	local Int is refreshMs: 1000;
	local Function(Boolean) is onPinChanged: local Function(Boolean is _p){};
	local Function(Int) is onOpacityChanged: local Function(Int is _pct){};
	local Function() is onExited: local Function(){};

	local StringListEmitter is tabTitlesEm: (initial: [MonitorLabels:TAB_STATUS, MonitorLabels:TAB_MANAGE]);
	local IntEmitter is selectedTabEm: (initial: 0);
	local BoolEmitter is pinnedEm: (initial: false);
	local BoolEmitter is opacityOpenEm: (initial: false);
	local FloatEmitter is opacityPctEm: (initial: 100.0);
	local ListEmitter of ChartSeries is cpuSeriesEm: ();
	local ListEmitter of ChartSeries is memSeriesEm: ();
	local FloatEmitter is memMaxMbEm: (initial: 64.0);
	local ListEmitter of ChartSeries is gpuSeriesEm: ();
	local ListEmitter of ChartSeries is netSeriesEm: ();
	local ListEmitter of ChartSeries is ioSeriesEm: ();
	local FloatEmitter is ioMaxMbEm: (initial: 1.0);
	local TextEmitter is cpuTitleEm: (initial: MonitorLabels:CPU);
	local TextEmitter is memTitleEm: (initial: MonitorLabels:MEM);
	local TextEmitter is gpuTitleEm: (initial: MonitorLabels:GPU_TOTAL);
	local BoolEmitter is hasGpuEm: (initial: false);
	local BoolEmitter is noGpuEm: (initial: true);
	local BoolEmitter is hasIoEm: (initial: false);
	local TextEmitter is pidLabelEm: (initial: '');
	local TextEmitter is ppidLabelEm: (initial: '-');
	local TextEmitter is userGroupLabelEm: (initial: '-');
	local TextEmitter is threadsLabelEm: (initial: '0');
	local TextEmitter is handlesLabelEm: (initial: '0');
	local TextEmitter is priorityLabelEm: (initial: '-');
	local TextEmitter is exePathLabelEm: (initial: '-');

	local Array of Float is cpuHist: Array();
	local Array of Float is memHist: Array();
	local Array of Float is gpuHist: Array();
	local Array of Float is ioReadHist: Array();
	local Array of Float is ioWriteHist: Array();
	local Int is prevCpuUs: 0;
	local Int is prevIoRead: 0;
	local Int is prevIoWrite: 0;
	local Int is prevSampleMs: 0;
	local Boolean is primed: false;
	local Boolean is exitNotified: false;

	## Initializes a mini-monitor coordinator for [pid] / [name].
	replace Function is init(
		Int is pid,
		String is name,
		IProcessProvider is provider,
		Int is windowSec: 30,
		Int is refreshMs: 1000,
		String is user: '',
		String is group: '',
		Int is ppid: 0,
		Function(Boolean) is onPinChanged: local Function(Boolean is _p){},
		Function(Int) is onOpacityChanged: local Function(Int is _pct){},
		Function() is onExited: local Function(){}
	){
		targetPid: pid;
		targetName: name;
		:provider: provider;
		local Int is detectedCores: provider:threadCount();
		coreCount: if({ detectedCores > 0 }, { detectedCores }, { 1 });
		:windowSec: if({ windowSec >= 5 }, { windowSec }, { 30 });
		:refreshMs: if({ refreshMs > 0 }, { refreshMs }, { 1000 });
		:onPinChanged: onPinChanged;
		:onOpacityChanged: onOpacityChanged;
		:onExited: onExited;
		pidLabelEm:emit(value: "{{pid}}");
		if { ppid > 0 } then { ppidLabelEm:emit(value: "{{ppid}}"); }
		if { user:length() > 0 || group:length() > 0 } then {
			userGroupLabelEm:emit(value: if({ group:length() > 0 }, { "{{user}} / {{group}}" }, { user }));
		}
		applySnapshot(snap: MiniMonitorCoordinator:sampleSnapshot(provider: provider, pid: pid, name: name, user: user, group: group, ppid: ppid));
	}

	## Samples per-PID metrics via [provider] on a background worker thread.
	held Function of ProcessDetailSnapshot is sampleSnapshot(
		IProcessProvider is provider,
		Int is pid,
		String is name,
		String is user: '',
		String is group: '',
		Int is ppid: 0
	){
		local Int is nowMs: Time:monotonicMs();
		if { !provider:canInspectPid(pid: pid) } then {
			return ProcessDetailSnapshot(pid: pid, alive: false, name: name, user: user, group: group, ppid: ppid, sampledAtMs: nowMs);
		}
		local Int is cpuUs: provider:pidCpuTimeUs(pid: pid);
		local Int is memKb: provider:pidMemoryKb(pid: pid);
		local Int is gpuPct: provider:pidGpuPct(pid: pid);
		local Array of Int is io: provider:pidIoBytes(pid: pid);
		local Boolean is hasIo: io:length() >= 2;
		local Int is rBytes: if({ hasIo }, { io:get(index: 0, default: 0) }, { 0 });
		local Int is wBytes: if({ hasIo }, { io:get(index: 1, default: 0) }, { 0 });
		local Array of String is details: provider:pidDetails(pid: pid);
		local String is exePath: details:get(index: 0, default: '');
		local Int is startMs: FormatUtil:parseUInt(s: details:get(index: 1, default: '0'));
		local Int is prio: FormatUtil:parseUInt(s: details:get(index: 2, default: '0'));
		local Int is handles: FormatUtil:parseUInt(s: details:get(index: 3, default: '0'));
		return ProcessDetailSnapshot(
			pid: pid,
			alive: true,
			name: name,
			user: user,
			group: group,
			ppid: ppid,
			exePath: exePath,
			startTimeMs: startMs,
			priority: prio,
			handles: handles,
			cpuUs: cpuUs,
			memKb: memKb,
			gpuPct: gpuPct,
			ioReadBytes: rBytes,
			ioWriteBytes: wBytes,
			hasIo: hasIo,
			sampledAtMs: nowMs
		);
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

	## Updates history window duration (seconds) and trims rolling series.
	Function is setWindowSec(Int is sec){
		if { sec < 5 || sec > 3600 } then { return; }
		windowSec: sec;
		local Int is cap: sampleCap();
		trimArray(arr: cpuHist, cap: cap);
		trimArray(arr: memHist, cap: cap);
		trimArray(arr: gpuHist, cap: cap);
		trimArray(arr: ioReadHist, cap: cap);
		trimArray(arr: ioWriteHist, cap: cap);
		publishCharts();
	}

	## Updates refresh interval (ms) and trims rolling series.
	Function is setRefreshMs(Int is ms){
		if { ms <= 0 } then { return; }
		refreshMs: ms;
		local Int is cap: sampleCap();
		trimArray(arr: cpuHist, cap: cap);
		trimArray(arr: memHist, cap: cap);
		trimArray(arr: gpuHist, cap: cap);
		trimArray(arr: ioReadHist, cap: cap);
		trimArray(arr: ioWriteHist, cap: cap);
		publishCharts();
	}

	local Function of Float is maxIn(Array of Float is arr, Float is floorVal){
		local Float is m: floorVal;
		times arr:length() { (Int is i)
			local Float is v: arr:get(index: i, default: 0.0);
			if { v > m } then { m: v; }
		}
		return m;
	}

	local Function is publishCharts(){
		cpuSeriesEm:emit(value: [ChartSeries(
			name: MonitorLabels:CPU,
			values: copyArray(src: cpuHist),
			color: ChartColor:ACCENT,
			fillAlpha: 64,
			strokeWidthPt: 1.5
		)]);
		local Float is memPeak: maxIn(arr: memHist, floorVal: 1.0);
		memMaxMbEm:emit(value: memPeak * 1.2);
		memSeriesEm:emit(value: [ChartSeries(
			name: MonitorLabels:MEM,
			values: copyArray(src: memHist),
			color: ChartColor:PASSIVE,
			fillAlpha: 64,
			strokeWidthPt: 1.5
		)]);
		if { hasGpuEm:current() } then {
			gpuSeriesEm:emit(value: [ChartSeries(
				name: MonitorLabels:GPU,
				values: copyArray(src: gpuHist),
				color: ChartColor:POSITIVE,
				fillAlpha: 64,
				strokeWidthPt: 1.5
			)]);
		} else {
			gpuSeriesEm:emit(value: []);
		}
		if { hasIoEm:current() } then {
			local Float is peakR: maxIn(arr: ioReadHist, floorVal: 0.1);
			local Float is peakW: maxIn(arr: ioWriteHist, floorVal: peakR);
			ioMaxMbEm:emit(value: peakW * 1.2);
			ioSeriesEm:emit(value: [
				ChartSeries(name: MonitorLabels:READ, values: copyArray(src: ioReadHist), color: ChartColor:POSITIVE, fillAlpha: 32, strokeWidthPt: 1.4),
				ChartSeries(name: MonitorLabels:WRITE, values: copyArray(src: ioWriteHist), color: ChartColor:ALERT, fillAlpha: 32, strokeWidthPt: 1.4)
			]);
		} else {
			ioSeriesEm:emit(value: []);
		}
	}

	## Applies a fresh background [ProcessDetailSnapshot]; notifies [onExited] once if the PID died.
	Function is applySnapshot(ProcessDetailSnapshot is snap){
		if { !snap:alive } then {
			if { !exitNotified } then {
				exitNotified: true;
				local Function() is cb: onExited;
				cb();
			}
			return;
		}
		local Int is cap: sampleCap();
		local Float is cpuPct: 0.0;
		local Float is rMbS: 0.0;
		local Float is wMbS: 0.0;
		local Int is elapsedMs: if({ prevSampleMs > 0 && snap:sampledAtMs > prevSampleMs }, { snap:sampledAtMs - prevSampleMs }, { 0 });
		if { primed && elapsedMs > 0 } then {
			local Int is dCpu: snap:cpuUs - prevCpuUs;
			if { dCpu > 0 } then {
				local Int is tenths: dCpu / (elapsedMs * coreCount);
				cpuPct: (tenths as Float) / 10.0;
				if { cpuPct > 100.0 } then { cpuPct: 100.0; }
			}
			if { snap:hasIo } then {
				local Int is dR: snap:ioReadBytes - prevIoRead;
				local Int is dW: snap:ioWriteBytes - prevIoWrite;
				if { dR > 0 } then { rMbS: ((dR as Float) / 1048576.0) / ((elapsedMs as Float) / 1000.0); }
				if { dW > 0 } then { wMbS: ((dW as Float) / 1048576.0) / ((elapsedMs as Float) / 1000.0); }
			}
		}
		prevCpuUs: snap:cpuUs;
		prevIoRead: snap:ioReadBytes;
		prevIoWrite: snap:ioWriteBytes;
		prevSampleMs: snap:sampledAtMs;
		primed: true;

		local Float is memMb: (snap:memKb as Float) / 1024.0;
		cpuHist:add(item: cpuPct);
		memHist:add(item: memMb);
		trimArray(arr: cpuHist, cap: cap);
		trimArray(arr: memHist, cap: cap);
		if { snap:gpuPct >= 0 } then {
			hasGpuEm:emit(value: true);
			noGpuEm:emit(value: false);
			gpuTitleEm:emit(value: MonitorLabels:GPU);
			gpuHist:add(item: snap:gpuPct as Float);
			trimArray(arr: gpuHist, cap: cap);
		}
		if { snap:hasIo } then {
			hasIoEm:emit(value: true);
			ioReadHist:add(item: rMbS);
			ioWriteHist:add(item: wMbS);
			trimArray(arr: ioReadHist, cap: cap);
			trimArray(arr: ioWriteHist, cap: cap);
		}

		cpuTitleEm:emit(value: "{{MonitorLabels:CPU}} · {{FormatUtil:formatTenths(tenths: (cpuPct * 10.0 + 0.5) as Int)}}%");
		memTitleEm:emit(value: "{{MonitorLabels:MEM}} · {{FormatUtil:formatMemoryKb(kb: snap:memKb)}}");
		handlesLabelEm:emit(value: "{{snap:handles}}");
		priorityLabelEm:emit(value: "{{snap:priority}}");
		if { snap:exePath:length() > 0 } then { exePathLabelEm:emit(value: snap:exePath); }
		publishCharts();
	}

	replace Function of String is windowTitle(){ "{{targetName}} ({{targetPid}})" }
	replace Function of StringListEmitter is tabTitles(){ tabTitlesEm }
	replace Function of IntEmitter is selectedTab(){ selectedTabEm }
	replace Function of BoolEmitter is pinned(){ pinnedEm }
	replace Function of String is pinIcon(){ MonitorIcons:load(path: MonitorIcons:PIN) }
	replace Function of BoolEmitter is opacityOpen(){ opacityOpenEm }
	replace Function of FloatEmitter is opacityPct(){ opacityPctEm }
	replace Function of String is opacityIcon(){ MonitorIcons:load(path: MonitorIcons:OPACITY) }
	replace Function of ListEmitter of ChartSeries is cpuSeries(){ cpuSeriesEm }
	replace Function of ListEmitter of ChartSeries is memSeries(){ memSeriesEm }
	replace Function of FloatEmitter is memMaxMb(){ memMaxMbEm }
	replace Function of ListEmitter of ChartSeries is gpuSeries(){ gpuSeriesEm }
	replace Function of ListEmitter of ChartSeries is netSeries(){ netSeriesEm }
	replace Function of ListEmitter of ChartSeries is ioSeries(){ ioSeriesEm }
	replace Function of FloatEmitter is ioMaxMb(){ ioMaxMbEm }
	replace Function of TextEmitter is cpuTitle(){ cpuTitleEm }
	replace Function of TextEmitter is memTitle(){ memTitleEm }
	replace Function of TextEmitter is gpuTitle(){ gpuTitleEm }
	replace Function of BoolEmitter is hasGpu(){ hasGpuEm }
	replace Function of BoolEmitter is noGpu(){ noGpuEm }
	replace Function of BoolEmitter is hasIo(){ hasIoEm }
	replace Function of TextEmitter is pidLabel(){ pidLabelEm }
	replace Function of TextEmitter is ppidLabel(){ ppidLabelEm }
	replace Function of TextEmitter is userGroupLabel(){ userGroupLabelEm }
	replace Function of TextEmitter is threadsLabel(){ threadsLabelEm }
	replace Function of TextEmitter is handlesLabel(){ handlesLabelEm }
	replace Function of TextEmitter is priorityLabel(){ priorityLabelEm }
	replace Function of TextEmitter is exePathLabel(){ exePathLabelEm }

	replace Function of Boolean is canPause(){ provider:supportsAction(action: ProcessAction:PAUSE) }
	replace Function of Boolean is canResume(){ provider:supportsAction(action: ProcessAction:RESUME) }
	replace Function of Boolean is canInterrupt(){ provider:supportsAction(action: ProcessAction:INTERRUPT) }
	replace Function of Boolean is canReload(){ provider:supportsAction(action: ProcessAction:HANGUP) }
	replace Function of Boolean is canTerminate(){ provider:supportsAction(action: ProcessAction:TERMINATE) }
	replace Function of Boolean is canKill(){ provider:supportsAction(action: ProcessAction:KILL) }
	replace Function of String is pauseIcon(){ MonitorIcons:forProcessAction(action: ProcessAction:PAUSE) }
	replace Function of String is resumeIcon(){ MonitorIcons:forProcessAction(action: ProcessAction:RESUME) }
	replace Function of String is interruptIcon(){ MonitorIcons:forProcessAction(action: ProcessAction:INTERRUPT) }
	replace Function of String is reloadIcon(){ MonitorIcons:forProcessAction(action: ProcessAction:HANGUP) }
	replace Function of String is terminateIcon(){ MonitorIcons:forProcessAction(action: ProcessAction:TERMINATE) }
	replace Function of String is killIcon(){ MonitorIcons:forProcessAction(action: ProcessAction:KILL) }

	replace Function is onTabChange(Int is idx){
		if { idx >= 0 && idx <= 1 } then { selectedTabEm:emit(value: idx); }
	}

	replace Function is togglePin(){
		local Boolean is next: !pinnedEm:current();
		pinnedEm:emit(value: next);
		local Function(Boolean) is cb: onPinChanged;
		cb(next);
	}

	replace Function is toggleOpacityPopover(){
		opacityOpenEm:emit(value: !opacityOpenEm:current());
	}

	replace Function is onOpacityChange(Float is pct){
		local Float is clamped: pct;
		if { clamped < 20.0 } then { clamped: 20.0; }
		if { clamped > 100.0 } then { clamped: 100.0; }
		opacityPctEm:emit(value: clamped);
		local Function(Int) is cb: onOpacityChanged;
		cb((clamped + 0.5) as Int);
	}

	replace Function is pauseProcess(){ provider:sendAction(pid: targetPid, action: ProcessAction:PAUSE); }
	replace Function is resumeProcess(){ provider:sendAction(pid: targetPid, action: ProcessAction:RESUME); }
	replace Function is interruptProcess(){ provider:sendAction(pid: targetPid, action: ProcessAction:INTERRUPT); }
	replace Function is reloadProcess(){ provider:sendAction(pid: targetPid, action: ProcessAction:HANGUP); }
	replace Function is terminateProcess(){ provider:sendAction(pid: targetPid, action: ProcessAction:TERMINATE); }
	replace Function is killProcess(){ provider:sendAction(pid: targetPid, action: ProcessAction:KILL); }
}
