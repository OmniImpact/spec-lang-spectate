#! Package specLangSpectate:coordinator
#! Per-process mini-monitor coordinator implementing [IMiniMonitorCoordinator].

## Tracks rolling CPU, Memory, GPU, Network, and I/O mini-charts and Manage cards for one PID.
Class of IMiniMonitorCoordinator, IRefreshListener is MiniMonitorCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, FloatEmitter, IntEmitter, ListEmitter, StringListEmitter, TextEmitter]],
		['base', 'struct', Array],
		['base', 'sys', [ProcessAction, ProcessInfo]],
		['specLangSpectate', 'coordinator', [ProcessActionCapabilities]],
		['specLangSpectate', 'coordinator', 'interfaces', [IClock, IIconProvider, IMiniMonitorCoordinator, IMiniMonitorWindowPort, IProcessProvider, IRefreshListener]],
		['specLangSpectate', 'model', [ChartSeriesData, ChartSeriesRole, MiniProcessCardRow, ProcessDetailSnapshot]],
		['specLangSpectate', 'util', [FormatUtil, MetricMath, MonitorIcons, MonitorLabels, ProcessTreeBuilder]]
	];

	local String is windowKey: '';
	local Int is targetPid: 0;
	local Int is selectedCardPid: 0;
	local String is targetName: '';
	local Boolean is includeChildren: false;
	local Int is descendantCount: 0;
	local IProcessProvider is provider;
	local IIconProvider is icons;
	local IMiniMonitorWindowPort is windowPort;
	local ProcessActionCapabilities is caps;
	local Int is coreCount: 1;
	local Int is windowSec: 30;
	local Int is refreshMs: 1000;
	local Boolean is pinnedState: false;
	local Boolean is hasPerPidGpu: false;
	local Boolean is hasIoState: false;

	replace StringListEmitter is tabTitles: (initial: [MonitorLabels:TAB_STATUS, MonitorLabels:TAB_MANAGE]);
	replace IntEmitter is selectedTab: (initial: 0);
	replace BoolEmitter is opacityOpen: (initial: false);
	replace FloatEmitter is opacityPct: (initial: 100.0);
	replace ListEmitter of ChartSeriesData is cpuSeries: ();
	replace ListEmitter of ChartSeriesData is memSeries: ();
	replace FloatEmitter is memMax: (initial: 64.0);
	replace TextEmitter is memUnit: (initial: ' MB');
	replace ListEmitter of ChartSeriesData is gpuSeries: ();
	replace ListEmitter of ChartSeriesData is gpuMemorySeries: ();
	replace FloatEmitter is gpuMemoryMaxGb: (initial: 1.0);
	replace ListEmitter of ChartSeriesData is netSeries: ();
	replace FloatEmitter is netMaxMb: (initial: 1.0);
	replace ListEmitter of ChartSeriesData is ioSeries: ();
	replace FloatEmitter is ioMaxMb: (initial: 1.0);
	replace TextEmitter is cpuTitle: (initial: MonitorLabels:CPU);
	replace TextEmitter is memTitle: (initial: MonitorLabels:MEM);
	replace TextEmitter is gpuTitle: (initial: MonitorLabels:GPU_TOTAL);
	replace ListEmitter of MiniProcessCardRow is detailCards: ();

	local ProcessDetailSnapshot is lastSnap: ();
	local String is lastCardsSig: '';
	local Array of Float is cpuHist: Array();
	local Array of Float is memHist: Array();
	local Array of Float is gpuHist: Array();
	local Array of Float is ioReadHist: Array();
	local Array of Float is ioWriteHist: Array();
	local [ChartSeriesData] is sysGpuFallback: [];
	local Int is prevCpuUs: 0;
	local Int is prevIoRead: 0;
	local Int is prevIoWrite: 0;
	local Int is prevSampleMs: 0;
	local Boolean is primed: false;
	local Boolean is exitNotified: false;

	## Initializes a mini-monitor coordinator for [pid] / [name] with injected ports.
	replace Function is init(
		String is windowKey: '',
		Int is pid,
		String is name,
		IProcessProvider is provider,
		IClock is clock,
		IIconProvider is icons,
		IMiniMonitorWindowPort is windowPort,
		Int is windowSec: 30,
		Int is refreshMs: 1000,
		String is user: '',
		String is group: '',
		Int is ppid: 0,
		Boolean is includeChildren: false
	){
		:windowKey: if({ windowKey:length() > 0 }, { windowKey }, { if({ includeChildren }, { "g:{{pid}}" }, { "p:{{pid}}" }) });
		targetPid: pid;
		selectedCardPid: pid;
		targetName: name;
		:includeChildren: includeChildren;
		:provider: provider;
		:icons: icons;
		:windowPort: windowPort;
		caps: (provider: provider, icons: icons);
		local Int is detectedCores: provider:threadCount();
		coreCount: if({ detectedCores > 0 }, { detectedCores }, { 1 });
		:windowSec: if({ windowSec >= 5 }, { windowSec }, { 30 });
		:refreshMs: if({ refreshMs > 0 }, { refreshMs }, { 1000 });
		if { pid > 0 } then {
			applySnapshot(snap: MiniMonitorCoordinator:sampleSnapshot(
				provider: provider, clock: clock, pid: pid, name: name, user: user, group: group, ppid: ppid, includeChildren: includeChildren
			));
		}
	}

	local held Function of ProcessDetailSnapshot is sampleSinglePid(
		IProcessProvider is provider,
		Int is pid,
		String is name,
		String is user,
		String is group,
		Int is ppid,
		Int is directChildren,
		Int is nowMs,
		Boolean is isGroup: false,
		[ProcessDetailSnapshot] is children: []
	){
		if { !provider:canInspectPid(pid: pid) } then {
			return ProcessDetailSnapshot(
				pid: pid, alive: false, name: name, user: user, group: group, ppid: ppid,
				directChildren: directChildren, isGroup: isGroup, children: children, sampledAtMs: nowMs
			);
		}
		local Array of Int is io: provider:pidIoBytes(pid: pid);
		local Boolean is hasIo: io:length() >= 2;
		local Array of String is details: provider:pidDetails(pid: pid);
		return ProcessDetailSnapshot(
			pid: pid,
			alive: true,
			name: name,
			user: user,
			group: group,
			ppid: ppid,
			exePath: details:get(index: 0, default: ''),
			startTimeMs: FormatUtil:parseUInt(s: details:get(index: 1, default: '0'), default: 0),
			priority: FormatUtil:parseInt(s: details:get(index: 2, default: '0'), default: 0),
			handles: FormatUtil:parseUInt(s: details:get(index: 3, default: '0'), default: 0),
			directChildren: directChildren,
			cpuUs: provider:pidCpuTimeUs(pid: pid),
			memKb: provider:pidMemoryKb(pid: pid),
			gpuPct: provider:pidGpuPct(pid: pid),
			ioReadBytes: if({ hasIo }, { io:get(index: 0, default: 0) }, { 0 }),
			ioWriteBytes: if({ hasIo }, { io:get(index: 1, default: 0) }, { 0 }),
			hasIo: hasIo,
			isGroup: isGroup,
			children: children,
			sampledAtMs: nowMs
		);
	}

	local held Function is sortByPidAsc(Array of ProcessDetailSnapshot is list){
		local Int is n: list:length();
		local Int is i: 1;
		while { i < n } {
			local ProcessDetailSnapshot is item: list:get(index: i);
			local Int is j: i - 1;
			while { j >= 0 && list:get(index: j):pid() > item:pid() } {
				list:set(index: j + 1, item: list:get(index: j));
				j: j - 1;
			}
			list:set(index: j + 1, item: item);
			i++;
		}
	}

	## Samples per-PID metrics (and live descendants when [includeChildren] is `true`).
	held Function of ProcessDetailSnapshot is sampleSnapshot(
		IProcessProvider is provider,
		IClock is clock,
		Int is pid,
		String is name,
		String is user: '',
		String is group: '',
		Int is ppid: 0,
		Boolean is includeChildren: false
	){
		local Int is nowMs: clock:monotonicMs();
		local Array of ProcessInfo is procs: provider:listProcesses();
		local ProcessInfo is rootInfo: (pid: pid, name: name, user: user, group: group, ppid: ppid);
		times procs:length() { (Int is i)
			local ProcessInfo is p: procs:get(index: i);
			if { p:pid == pid } then {
				rootInfo: ProcessInfo(
					pid: pid,
					name: if({ p:name:length() > 0 }, { p:name }, { name }),
					user: if({ p:user:length() > 0 }, { p:user }, { user }),
					group: if({ p:group:length() > 0 }, { p:group }, { group }),
					ppid: if({ p:ppid > 0 }, { p:ppid }, { ppid })
				);
			}
		}
		local Int is rootKids: ProcessTreeBuilder:countDirectChildren(procs: procs, pid: pid);
		local ProcessDetailSnapshot is probe: MiniMonitorCoordinator:sampleSinglePid(
			provider: provider, pid: pid, name: rootInfo:name, user: rootInfo:user, group: rootInfo:group,
			ppid: rootInfo:ppid, directChildren: rootKids, nowMs: nowMs, isGroup: includeChildren
		);
		if { !includeChildren || !probe:alive() } then { return probe; }
		local Array of Int is subPids: ProcessTreeBuilder:collectSubtreePids(procs: procs, rootPid: pid);
		local Array of ProcessDetailSnapshot is childArr: Array();
		times subPids:length() { (Int is i)
			local Int is cid: subPids:get(index: i, default: 0);
			if { cid > 0 && cid != pid } then {
				times procs:length() { (Int is j)
					local ProcessInfo is cp: procs:get(index: j);
					if { cp:pid == cid } then {
						local Int is cKids: ProcessTreeBuilder:countDirectChildren(procs: procs, pid: cid);
						local ProcessDetailSnapshot is cs: MiniMonitorCoordinator:sampleSinglePid(
							provider: provider, pid: cid, name: cp:name, user: cp:user, group: cp:group,
							ppid: cp:ppid, directChildren: cKids, nowMs: nowMs
						);
						if { cs:alive() } then { childArr:add(item: cs); }
					}
				}
			}
		}
		MiniMonitorCoordinator:sortByPidAsc(list: childArr);
		local [ProcessDetailSnapshot] is childList: [];
		times childArr:length() { (Int is i)
			childList:push(item: childArr:get(index: i));
		}
		return MiniMonitorCoordinator:sampleSinglePid(
			provider: provider, pid: pid, name: rootInfo:name, user: rootInfo:user, group: rootInfo:group,
			ppid: rootInfo:ppid, directChildren: rootKids, nowMs: nowMs, isGroup: true, children: childList
		);
	}

	## Updates system-wide GPU/VRAM/Network fallback series forwarded from host coordinators.
	Function is updateSystemSeries(
		[ChartSeriesData] is gpuUsage,
		[ChartSeriesData] is gpuMem,
		Float is gpuMemMax,
		[ChartSeriesData] is net,
		Float is netMax
	){
		sysGpuFallback: gpuUsage;
		gpuMemorySeries:emit(value: gpuMem);
		gpuMemoryMaxGb:emit(value: gpuMemMax);
		netSeries:emit(value: net);
		netMaxMb:emit(value: netMax);
		if { !hasPerPidGpu } then {
			gpuSeries:emit(value: sysGpuFallback);
			gpuTitle:emit(value: MonitorLabels:GPU_TOTAL);
		}
	}

	## Updates the active refresh interval and trims rolling histories.
	replace Function is onRefreshMsChanged(Int is ms){ setRefreshMs(ms: ms); }

	## Updates refresh interval (ms) and trims rolling series.
	Function is setRefreshMs(Int is ms){
		if { ms <= 0 } then { return; }
		refreshMs: ms;
		local Int is cap: sampleCap();
		MetricMath:trimFloatHist(arr: cpuHist, cap: cap);
		MetricMath:trimFloatHist(arr: memHist, cap: cap);
		MetricMath:trimFloatHist(arr: gpuHist, cap: cap);
		MetricMath:trimFloatHist(arr: ioReadHist, cap: cap);
		MetricMath:trimFloatHist(arr: ioWriteHist, cap: cap);
		publishCharts();
	}

	local Function of Int is sampleCap(){
		return MetricMath:sampleCap(windowSec: windowSec, refreshMs: refreshMs, minCap: 5, maxCap: 300);
	}

	local Function is publishCharts(){
		cpuSeries:emit(value: [ChartSeriesData(name: MonitorLabels:CPU, values: MetricMath:copyFloatHist(src: cpuHist), role: ChartSeriesRole:CPU_CORE)]);
		local Float is memPeak: MetricMath:maxIn(arr: memHist, floorVal: 1.0);
		local Float is memCeilMb: memPeak * 1.2;
		local Boolean is useGb: memCeilMb >= 1024.0;
		memUnit:emit(value: if({ useGb }, { ' GB' }, { ' MB' }));
		memMax:emit(value: if({ useGb }, { memCeilMb / 1024.0 }, { memCeilMb }));
		memSeries:emit(value: [ChartSeriesData(
			name: MonitorLabels:MEM,
			values: MetricMath:copyFloatHist(src: memHist, divisor: if({ useGb }, { 1024.0 }, { 1.0 })),
			role: ChartSeriesRole:MEM_USED
		)]);
		if { hasPerPidGpu } then {
			gpuTitle:emit(value: MonitorLabels:GPU);
			gpuSeries:emit(value: [ChartSeriesData(name: MonitorLabels:GPU, values: MetricMath:copyFloatHist(src: gpuHist), role: ChartSeriesRole:GPU_USAGE)]);
		} else {
			gpuTitle:emit(value: MonitorLabels:GPU_TOTAL);
			gpuSeries:emit(value: sysGpuFallback);
		}
		if { hasIoState } then {
			local Float is peakR: MetricMath:maxIn(arr: ioReadHist, floorVal: 0.1);
			local Float is peakW: MetricMath:maxIn(arr: ioWriteHist, floorVal: peakR);
			ioMaxMb:emit(value: peakW * 1.2);
			ioSeries:emit(value: [
				ChartSeriesData(name: MonitorLabels:READ, values: MetricMath:copyFloatHist(src: ioReadHist), role: ChartSeriesRole:IO_READ),
				ChartSeriesData(name: MonitorLabels:WRITE, values: MetricMath:copyFloatHist(src: ioWriteHist), role: ChartSeriesRole:IO_WRITE)
			]);
		} else {
			ioSeries:emit(value: []);
		}
	}

	local Function of MiniProcessCardRow is buildCardRow(ProcessDetailSnapshot is p){
		local Int is cardPid: p:pid();
		local String is ppidStr: if({ p:ppid() > 0 }, { "{{p:ppid()}}" }, { '-' });
		local String is uStr: if({ p:user():length() > 0 }, { p:user() }, { '-' });
		local String is gStr: if({ p:group():length() > 0 }, { p:group() }, { '-' });
		local String is pathStr: if({ p:exePath():length() > 0 }, { p:exePath() }, { '-' });
		local String is line1: "{{MonitorLabels:KEY_PID}} {{cardPid}} · {{MonitorLabels:KEY_PARENT}} {{ppidStr}} · {{MonitorLabels:KEY_PRIORITY}} {{p:priority()}} · {{MonitorLabels:KEY_HANDLES}} {{p:handles()}}";
		local String is line2: "{{MonitorLabels:KEY_USER}} {{uStr}} · {{MonitorLabels:KEY_GROUP}} {{gStr}} · {{MonitorLabels:KEY_CHILDREN}} {{p:directChildren()}}";
		local String is line3: "{{MonitorLabels:KEY_PATH}} {{pathStr}}";
		local MiniMonitorCoordinator is selfRef: :;
		return MiniProcessCardRow(
			pid: cardPid,
			selected: cardPid == selectedCardPid,
			title: p:name(),
			line1: line1,
			line2: line2,
			line3: line3,
			onSelect: local Function(){ selfRef:selectCardPid(pid: cardPid); }
		);
	}

	local Function is emitDetailCards(ProcessDetailSnapshot is snap){
		local [MiniProcessCardRow] is cards: [buildCardRow(p: snap)];
		local [ProcessDetailSnapshot] is kids: snap:children();
		times kids:length() { (Int is i)
			cards:push(item: buildCardRow(p: kids:get(index: i)));
		}
		local Array of String is sigParts: Array();
		times cards:length() { (Int is j)
			local MiniProcessCardRow is c: cards:get(index: j, default: MiniProcessCardRow());
			sigParts:add(item: "{{c:pid()}}|{{c:selected()}}|{{c:title()}}|{{c:line1()}}|{{c:line2()}}|{{c:line3()}}");
		}
		local String is sig: sigParts:join(separator: "\n");
		if { sig != lastCardsSig } then {
			lastCardsSig: sig;
			detailCards:emit(value: cards);
		}
	}

	## Applies a fresh background [ProcessDetailSnapshot]; closes window port once if root PID exited.
	Function is applySnapshot(ProcessDetailSnapshot is snap){
		if { !snap:alive() } then {
			if { !exitNotified } then {
				exitNotified: true;
				windowPort:close(key: windowKey);
			}
			return;
		}
		lastSnap: snap;
		local [ProcessDetailSnapshot] is kids: snap:children();
		descendantCount: kids:length();
		local Int is sumCpuUs: snap:cpuUs();
		local Int is sumMemKb: snap:memKb();
		local Int is sumIoRead: snap:ioReadBytes();
		local Int is sumIoWrite: snap:ioWriteBytes();
		local Boolean is anyIo: snap:hasIo();
		local Int is maxGpuPct: snap:gpuPct();
		local Boolean is selAlive: selectedCardPid == targetPid;
		times kids:length() { (Int is i)
			local ProcessDetailSnapshot is ch: kids:get(index: i);
			sumCpuUs: sumCpuUs + ch:cpuUs();
			sumMemKb: sumMemKb + ch:memKb();
			if { ch:hasIo() } then {
				anyIo: true;
				sumIoRead: sumIoRead + ch:ioReadBytes();
				sumIoWrite: sumIoWrite + ch:ioWriteBytes();
			}
			if { ch:gpuPct() > maxGpuPct } then { maxGpuPct: ch:gpuPct(); }
			if { ch:pid() == selectedCardPid } then { selAlive: true; }
		}
		if { !selAlive } then { selectedCardPid: targetPid; }

		local Int is cap: sampleCap();
		local Int is cpuTenths: 0;
		local Float is rMbS: 0.0;
		local Float is wMbS: 0.0;
		local Int is elapsedMs: MetricMath:elapsedMs(prevMs: prevSampleMs, nowMs: snap:sampledAtMs());
		if { primed && elapsedMs > 0 } then {
			cpuTenths: MetricMath:cpuPctTenths(deltaCpuUs: sumCpuUs - prevCpuUs, elapsedMs: elapsedMs, coreCount: coreCount);
			if { anyIo } then {
				rMbS: MetricMath:byteRateMb(deltaBytes: sumIoRead - prevIoRead, elapsedMs: elapsedMs);
				wMbS: MetricMath:byteRateMb(deltaBytes: sumIoWrite - prevIoWrite, elapsedMs: elapsedMs);
			}
		}
		prevCpuUs: sumCpuUs;
		prevIoRead: sumIoRead;
		prevIoWrite: sumIoWrite;
		prevSampleMs: snap:sampledAtMs();
		primed: true;

		cpuHist:add(item: (cpuTenths as Float) / 10.0);
		memHist:add(item: (sumMemKb as Float) / 1024.0);
		MetricMath:trimFloatHist(arr: cpuHist, cap: cap);
		MetricMath:trimFloatHist(arr: memHist, cap: cap);
		if { maxGpuPct >= 0 } then {
			hasPerPidGpu: true;
			gpuHist:add(item: maxGpuPct as Float);
			MetricMath:trimFloatHist(arr: gpuHist, cap: cap);
		}
		if { anyIo } then {
			hasIoState: true;
			ioReadHist:add(item: rMbS);
			ioWriteHist:add(item: wMbS);
			MetricMath:trimFloatHist(arr: ioReadHist, cap: cap);
			MetricMath:trimFloatHist(arr: ioWriteHist, cap: cap);
		}
		cpuTitle:emit(value: "{{MonitorLabels:CPU}} · {{FormatUtil:formatTenths(tenths: cpuTenths)}}%");
		memTitle:emit(value: "{{MonitorLabels:MEM}} · {{FormatUtil:formatMemoryKb(kb: sumMemKb)}}");
		emitDetailCards(snap: snap);
		publishCharts();
	}

	## Returns `true` if the monitored root process exited during sampling.
	Function of Boolean is hasExited(){ exitNotified }

	replace Function of String is windowTitle(){
		if { includeChildren && descendantCount > 0 } then {
			return "{{targetName}} ({{targetPid}}, +{{descendantCount}})";
		}
		return "{{targetName}} ({{targetPid}})";
	}

	replace Function of String is pinIcon(){ icons:icon(path: MonitorIcons:PIN) }
	replace Function of String is opacityIcon(){ icons:icon(path: MonitorIcons:OPACITY) }
	replace Function of Boolean is canPause(){ caps:canPause() }
	replace Function of Boolean is canResume(){ caps:canResume() }
	replace Function of Boolean is canInterrupt(){ caps:canInterrupt() }
	replace Function of Boolean is canReload(){ caps:canReload() }
	replace Function of Boolean is canTerminate(){ caps:canTerminate() }
	replace Function of Boolean is canKill(){ caps:canKill() }
	replace Function of String is pauseIcon(){ caps:pauseIcon() }
	replace Function of String is resumeIcon(){ caps:resumeIcon() }
	replace Function of String is interruptIcon(){ caps:interruptIcon() }
	replace Function of String is reloadIcon(){ caps:reloadIcon() }
	replace Function of String is terminateIcon(){ caps:terminateIcon() }
	replace Function of String is killIcon(){ caps:killIcon() }

	replace Function is onTabChange(Int is idx){
		if { idx >= 0 && idx <= 1 } then { selectedTab:emit(value: idx); }
	}

	replace Function is togglePin(){
		pinnedState: !pinnedState;
		windowPort:setPinned(key: windowKey, pinned: pinnedState);
	}

	replace Function is toggleOpacityPopover(){ opacityOpen:emit(value: !opacityOpen:current()); }

	replace Function is onOpacityChange(Float is pct){
		local Float is clamped: pct;
		if { clamped < 20.0 } then { clamped: 20.0; }
		if { clamped > 100.0 } then { clamped: 100.0; }
		opacityPct:emit(value: clamped);
		windowPort:setOpacity(key: windowKey, percent: (clamped + 0.5) as Int);
	}

	## Selects the process card PID targeted by the Manage action bar.
	Function is selectCardPid(Int is pid){
		if { pid <= 0 || pid == selectedCardPid } then { return; }
		selectedCardPid: pid;
		if { lastSnap:alive() } then { emitDetailCards(snap: lastSnap); }
	}

	replace Function is pauseProcess(){ provider:sendAction(pid: selectedCardPid, action: ProcessAction:PAUSE); }
	replace Function is resumeProcess(){ provider:sendAction(pid: selectedCardPid, action: ProcessAction:RESUME); }
	replace Function is interruptProcess(){ provider:sendAction(pid: selectedCardPid, action: ProcessAction:INTERRUPT); }
	replace Function is reloadProcess(){ provider:sendAction(pid: selectedCardPid, action: ProcessAction:HANGUP); }
	replace Function is terminateProcess(){ provider:sendAction(pid: selectedCardPid, action: ProcessAction:TERMINATE); }
	replace Function is killProcess(){ provider:sendAction(pid: selectedCardPid, action: ProcessAction:KILL); }
}
