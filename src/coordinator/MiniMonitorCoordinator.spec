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

	replace StringListEmitter is tabTitles: (initial: [MonitorLabels:TAB_STATUS, MonitorLabels:TAB_MANAGE]);
	replace IntEmitter is selectedTab: (initial: 0);
	replace BoolEmitter is pinned: (initial: false);
	replace BoolEmitter is opacityOpen: (initial: false);
	replace FloatEmitter is opacityPct: (initial: 100.0);
	replace ListEmitter of ChartSeries is cpuSeries: ();
	replace ListEmitter of ChartSeries is memSeries: ();
	replace FloatEmitter is memMaxMb: (initial: 64.0);
	replace ListEmitter of ChartSeries is gpuSeries: ();
	replace ListEmitter of ChartSeries is netSeries: ();
	replace ListEmitter of ChartSeries is ioSeries: ();
	replace FloatEmitter is ioMaxMb: (initial: 1.0);
	replace TextEmitter is cpuTitle: (initial: MonitorLabels:CPU);
	replace TextEmitter is memTitle: (initial: MonitorLabels:MEM);
	replace BoolEmitter is hasGpu: (initial: false);
	replace BoolEmitter is noGpu: hasGpu:not();
	replace TextEmitter is gpuTitle: hasGpu:mapText(whenTrue: MonitorLabels:GPU, whenFalse: MonitorLabels:GPU_TOTAL);
	replace BoolEmitter is hasIo: (initial: false);
	replace TextEmitter is pidLabel: (initial: '');
	replace TextEmitter is ppidLabel: (initial: '-');
	replace TextEmitter is userGroupLabel: (initial: '-');
	replace TextEmitter is threadsLabel: (initial: '0');
	replace TextEmitter is handlesLabel: (initial: '0');
	replace TextEmitter is priorityLabel: (initial: '-');
	replace TextEmitter is exePathLabel: (initial: '-');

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
		pidLabel:emit(value: "{{pid}}");
		if { ppid > 0 } then { ppidLabel:emit(value: "{{ppid}}"); }
		if { user:length() > 0 || group:length() > 0 } then {
			userGroupLabel:emit(value: if({ group:length() > 0 }, { "{{user}} / {{group}}" }, { user }));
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
		cpuSeries:emit(value: [ChartSeries(
			name: MonitorLabels:CPU,
			values: copyArray(src: cpuHist),
			color: ChartColor:ACCENT,
			fillAlpha: 64,
			strokeWidthPt: 1.5
		)]);
		local Float is memPeak: maxIn(arr: memHist, floorVal: 1.0);
		memMaxMb:emit(value: memPeak * 1.2);
		memSeries:emit(value: [ChartSeries(
			name: MonitorLabels:MEM,
			values: copyArray(src: memHist),
			color: ChartColor:PASSIVE,
			fillAlpha: 64,
			strokeWidthPt: 1.5
		)]);
		if { hasGpu:current() } then {
			gpuSeries:emit(value: [ChartSeries(
				name: MonitorLabels:GPU,
				values: copyArray(src: gpuHist),
				color: ChartColor:POSITIVE,
				fillAlpha: 64,
				strokeWidthPt: 1.5
			)]);
		} else {
			gpuSeries:emit(value: []);
		}
		if { hasIo:current() } then {
			local Float is peakR: maxIn(arr: ioReadHist, floorVal: 0.1);
			local Float is peakW: maxIn(arr: ioWriteHist, floorVal: peakR);
			ioMaxMb:emit(value: peakW * 1.2);
			ioSeries:emit(value: [
				ChartSeries(name: MonitorLabels:READ, values: copyArray(src: ioReadHist), color: ChartColor:POSITIVE, fillAlpha: 32, strokeWidthPt: 1.4),
				ChartSeries(name: MonitorLabels:WRITE, values: copyArray(src: ioWriteHist), color: ChartColor:ALERT, fillAlpha: 32, strokeWidthPt: 1.4)
			]);
		} else {
			ioSeries:emit(value: []);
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
			hasGpu:emit(value: true);
			gpuHist:add(item: snap:gpuPct as Float);
			trimArray(arr: gpuHist, cap: cap);
		}
		if { snap:hasIo } then {
			hasIo:emit(value: true);
			ioReadHist:add(item: rMbS);
			ioWriteHist:add(item: wMbS);
			trimArray(arr: ioReadHist, cap: cap);
			trimArray(arr: ioWriteHist, cap: cap);
		}

		cpuTitle:emit(value: "{{MonitorLabels:CPU}} · {{FormatUtil:formatTenths(tenths: (cpuPct * 10.0 + 0.5) as Int)}}%");
		memTitle:emit(value: "{{MonitorLabels:MEM}} · {{FormatUtil:formatMemoryKb(kb: snap:memKb)}}");
		handlesLabel:emit(value: "{{snap:handles}}");
		priorityLabel:emit(value: "{{snap:priority}}");
		if { snap:exePath:length() > 0 } then { exePathLabel:emit(value: snap:exePath); }
		publishCharts();
	}

	replace Function of String is windowTitle(){ "{{targetName}} ({{targetPid}})" }
	replace Function of String is pinIcon(){ MonitorIcons:load(path: MonitorIcons:PIN) }
	replace Function of String is opacityIcon(){ MonitorIcons:load(path: MonitorIcons:OPACITY) }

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
		if { idx >= 0 && idx <= 1 } then { selectedTab:emit(value: idx); }
	}

	replace Function is togglePin(){
		local Boolean is next: !pinned:current();
		pinned:emit(value: next);
		local Function(Boolean) is cb: onPinChanged;
		cb(next);
	}

	replace Function is toggleOpacityPopover(){
		opacityOpen:emit(value: !opacityOpen:current());
	}

	replace Function is onOpacityChange(Float is pct){
		local Float is clamped: pct;
		if { clamped < 20.0 } then { clamped: 20.0; }
		if { clamped > 100.0 } then { clamped: 100.0; }
		opacityPct:emit(value: clamped);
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
