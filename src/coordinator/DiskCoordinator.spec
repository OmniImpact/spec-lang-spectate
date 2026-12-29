#! Package specLangSpectate:coordinator
#! Coordinator managing physical disk grouping, partition usage, rolling I/O histories, and unmounted partitions.

## Implementation of [IDiskCoordinator].
Class of IDiskCoordinator is DiskCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, ListEmitter, TextEmitter]],
		['base', 'struct', Array],
		['base', 'sys', [DiskIoStats, DiskPartition]],
		['specLangSpectate', 'coordinator', ChartWindowState],
		['specLangSpectate', 'coordinator', 'interfaces', [IChartWindowCoordinator, IClock, IDiskCoordinator, IDiskProvider]],
		['specLangSpectate', 'model', [ChartSeriesData, ChartSeriesRole, DiskGroupRow, DiskIoRow, DiskSnapshot, DiskVolumeRow, UnmountedPartitionRow]],
		['specLangSpectate', 'util', [FormatUtil, MetricMath, MonitorLabels]]
	];

	local IDiskProvider is diskProvider;
	local IClock is clock;
	local ChartWindowState is winCtrl: ();
	local DiskSnapshot is lastSnap: ();
	replace ListEmitter of DiskGroupRow is diskGroups: ();
	replace ListEmitter of UnmountedPartitionRow is unmountedPartitions: ();
	replace BoolEmitter is hasUnmountedPartitions: (initial: false);
	replace ListEmitter of DiskVolumeRow is volumes: ();
	replace ListEmitter of DiskIoRow is unmatchedIo: ();
	replace BoolEmitter is hasUnmatchedIo: (initial: false);
	replace TextEmitter is summary: (initial: '');
	local [String: DiskIoStats] is prevDiskIoByDev: ();
	local [String: Array of Float] is readHistByDev: ();
	local [String: Array of Float] is writeHistByDev: ();
	local [String: DiskVolumeRow] is volByMount: ();
	local [String] is lastVolOrder: [];
	local [String: DiskGroupRow] is groupByKey: ();
	local [String] is lastGroupOrder: [];
	local [String: UnmountedPartitionRow] is unmountedByDev: ();
	local [String] is lastUnmountedOrder: [];
	local [String: DiskIoRow] is unmatchedByDev: ();
	local [String] is lastUnmatchedOrder: [];
	local DiskVolumeRow is emptyVol: ();
	local DiskGroupRow is emptyGroup: ();
	local UnmountedPartitionRow is emptyUnmounted: ();
	local DiskIoRow is emptyIo: ();
	local Int is prevDiskSampleMs: 0;
	local Boolean is hasDiskIo: false;

	## Initializes [DiskCoordinator] with [diskProvider] and [clock], sampling initial metrics.
	replace Function is init(IDiskProvider is diskProvider, IClock is clock){
		:diskProvider: diskProvider;
		:clock: clock;
		local DiskCoordinator is selfRef: :;
		winCtrl: (windowSec: 30, refreshMs: 1000, minCap: 5, maxCap: 300, onChanged: local Function(){ selfRef:onWindowChanged(); });
		hasDiskIo: diskProvider:supportsIo();
		applySnapshot(snap: DiskCoordinator:sampleSnapshot(provider: diskProvider, clock: clock));
	}

	## Returns the time-window controller for the Disk Status footer bar.
	replace Function of IChartWindowCoordinator is windowControl(){ winCtrl }

	local Function is onWindowChanged(){
		local Int is cap: winCtrl:sampleCap();
		local [String] is devs: readHistByDev:keys();
		times devs:length() { (Int is i)
			local String is dev: devs:get(index: i, default: '');
			local Array of Float is rH: readHistByDev:get(key: dev, default: Array());
			local Array of Float is wH: writeHistByDev:get(key: dev, default: Array());
			MetricMath:trimFloatHist(arr: rH, cap: cap);
			MetricMath:trimFloatHist(arr: wH, cap: cap);
			readHistByDev:set(key: dev, value: rH);
			writeHistByDev:set(key: dev, value: wH);
		}
		if { lastSnap:partitions():length() > 0 } then {
			applySnapshot(snap: lastSnap);
		}
	}

	## Samples mounted/unmounted partitions and block-device I/O counters via [provider] and [clock].
	held Function of DiskSnapshot is sampleSnapshot(IDiskProvider is provider, IClock is clock){
		local Int is nowMs: clock:monotonicMs();
		local Array of DiskPartition is parts: provider:listPartitions();
		local Array of DiskIoStats is ios: if({ provider:supportsIo() }, { provider:listDiskIo() }, { Array() });
		return DiskSnapshot(partitions: parts, ioStats: ios, sampledAtMs: nowMs);
	}

	local Function of String is deviceBaseName(String is devPath){
		local Array of String is parts: devPath:split(delimiter: '/');
		if { parts:length() == 0 } then { return devPath; }
		return parts:get(index: parts:length() - 1, default: devPath);
	}

	local Function of Boolean is isAsciiDigit(Int is b){
		return b >= 48 && b <= 57;
	}

	local Function of String is stripTrailingDigits(String is s){
		local Int is end: s:length();
		while { end > 0 && isAsciiDigit(b: s:byteAt(index: end - 1, default: 0)) } {
			end: end - 1;
		}
		if { end <= 0 || end == s:length() } then { return ''; }
		local String is trimmed: s:substring(start: 0, end: end);
		local Int is lastB: trimmed:byteAt(index: trimmed:length() - 1, default: 0);
		if { trimmed:length() > 1 && (lastB == 112 || lastB == 115) } then {
			if { isAsciiDigit(b: trimmed:byteAt(index: trimmed:length() - 2, default: 0)) } then {
				return trimmed:substring(start: 0, end: trimmed:length() - 1);
			}
		}
		return trimmed;
	}

	local Function of String is matchIoDevice(String is partDev, String is parentDisk, [String: DiskIoRow] is ioByDev){
		local String is base: deviceBaseName(devPath: partDev);
		if { ioByDev:has(key: base) } then { return base; }
		local String is parent: stripTrailingDigits(s: base);
		if { parent:length() > 0 && ioByDev:has(key: parent) } then { return parent; }
		if { parentDisk:length() > 0 && ioByDev:has(key: parentDisk) } then { return parentDisk; }
		return '';
	}

	local Function of Boolean is sameOrder([String] is a, [String] is b){
		if { a:length() != b:length() } then { return false; }
		times a:length() { (Int is i)
			if { a:get(index: i, default: '') != b:get(index: i, default: '') } then { return false; }
		}
		return true;
	}

	local Function of String is diskKeyFor(DiskPartition is p){
		if { p:parentDisk:length() > 0 } then { return p:parentDisk; }
		local String is base: deviceBaseName(devPath: p:device);
		local String is stripped: stripTrailingDigits(s: base);
		if { stripped:length() > 0 } then { return stripped; }
		return base;
	}

	local Function of String is formatDiskTitle(String is diskKey, DiskPartition is p){
		local String is head: if({ p:diskModel:length() > 0 }, { p:diskModel }, { diskKey });
		if { p:mediaType:length() > 0 } then { head: "{{head}} · {{p:mediaType}}"; }
		if { p:diskTotalBytes > 0 } then { head: "{{head}} · {{FormatUtil:formatGbFromBytes(bytes: p:diskTotalBytes)}}"; }
		return head;
	}

	local Function of [ChartSeriesData] is buildIoSeries(String is dev){
		local Array of Float is rHist: readHistByDev:get(key: dev, default: Array());
		local Array of Float is wHist: writeHistByDev:get(key: dev, default: Array());
		if { rHist:length() == 0 && wHist:length() == 0 } then { return []; }
		return [
			ChartSeriesData(name: MonitorLabels:READ, values: MetricMath:copyFloatHist(src: rHist), role: ChartSeriesRole:IO_READ),
			ChartSeriesData(name: MonitorLabels:WRITE, values: MetricMath:copyFloatHist(src: wHist), role: ChartSeriesRole:IO_WRITE)
		];
	}

	local Function of Float is computeIoMaxMb(String is dev){
		local Array of Float is rHist: readHistByDev:get(key: dev, default: Array());
		local Array of Float is wHist: writeHistByDev:get(key: dev, default: Array());
		local Float is peakR: MetricMath:maxIn(arr: rHist, floorVal: 0.5);
		local Float is peakW: MetricMath:maxIn(arr: wHist, floorVal: peakR);
		return peakW * 1.2;
	}

	local Function of DiskVolumeRow is upsertVolumeRow(DiskPartition is p, Boolean is hasIo, DiskIoRow is io){
		local String is usedShort: FormatUtil:formatMemoryKb(kb: p:usedBytes / 1024);
		local String is totalShort: FormatUtil:formatMemoryKb(kb: p:totalBytes / 1024);
		local String is usage: "{{usedShort}} / {{totalShort}} · {{FormatUtil:formatMemoryKb(kb: p:availBytes / 1024)}} free";
		local String is sub: if({ p:fsType:length() > 0 }, { "{{p:device}} · {{p:fsType}}" }, { p:device });
		local String is ioDev: if { hasIo } then { io:device() } else { '' };
		local String is ioHead: if { hasIo } then { io:heading:current() } else { '' };
		local String is ioRates: if { hasIo } then { io:ratesText:current() } else { '' };
		local String is ioTotals: if { hasIo } then { io:totalsText:current() } else { '' };
		local Float is ioAct: if { hasIo } then { io:activityRatio:current() } else { 0.0 };
		local [ChartSeriesData] is series: if { hasIo } then { buildIoSeries(dev: ioDev) } else { [] };
		local Float is maxMb: if { hasIo } then { computeIoMaxMb(dev: ioDev) } else { 1.0 };
		if { volByMount:has(key: p:mount) } then {
			local DiskVolumeRow is existing: volByMount:get(key: p:mount, default: emptyVol);
			existing:update(
				subtitle: sub, usageText: usage, usedRatio: p:usedRatio(),
				usedShortLabel: usedShort, totalShortLabel: totalShort,
				hasIo: hasIo, ioDevice: ioDev, ioHeading: ioHead, ioRatesText: ioRates,
				ioTotalsText: ioTotals, ioActivityRatio: ioAct, ioSeries: series, ioMaxMb: maxMb
			);
			return existing;
		}
		return DiskVolumeRow(
			mount: p:mount, subtitle: sub, usageText: usage, usedRatio: p:usedRatio(),
			usedShortLabel: usedShort, totalShortLabel: totalShort,
			hasIo: hasIo, ioDevice: ioDev, ioHeading: ioHead, ioRatesText: ioRates,
			ioTotalsText: ioTotals, ioActivityRatio: ioAct, ioSeries: series, ioMaxMb: maxMb
		);
	}

	local Function of DiskGroupRow is upsertGroupRow(String is key, String is title, [DiskVolumeRow] is rows){
		if { groupByKey:has(key: key) } then {
			local DiskGroupRow is existing: groupByKey:get(key: key, default: emptyGroup);
			existing:update(title: title, rows: rows);
			return existing;
		}
		return DiskGroupRow(key: key, title: title, partitions: rows);
	}

	local Function of UnmountedPartitionRow is upsertUnmountedRow(DiskPartition is p, Boolean is hasIo, DiskIoRow is io){
		local String is info: if({ p:parentDisk:length() > 0 }, { p:parentDisk }, { 'Disk' });
		if { p:mediaType:length() > 0 } then { info: "{{info}} · {{p:mediaType}}"; }
		if { p:totalBytes > 0 } then { info: "{{info}} · {{FormatUtil:formatMemoryKb(kb: p:totalBytes / 1024)}}"; }
		local String is rates: if({ hasIo }, { io:ratesText:current() }, { 'Unmounted' });
		if { unmountedByDev:has(key: p:device) } then {
			local UnmountedPartitionRow is existing: unmountedByDev:get(key: p:device, default: emptyUnmounted);
			existing:update(infoText: info, ioRatesText: rates);
			return existing;
		}
		return UnmountedPartitionRow(device: p:device, infoText: info, ioRatesText: rates);
	}

	local Function of DiskIoRow is upsertIoRow(String is dev, String is heading, String is rates, String is totals, Float is act){
		if { unmatchedByDev:has(key: dev) } then {
			local DiskIoRow is existing: unmatchedByDev:get(key: dev, default: emptyIo);
			existing:update(heading: heading, ratesText: rates, totalsText: totals, activityRatio: act);
			return existing;
		}
		return DiskIoRow(device: dev, heading: heading, ratesText: rates, totalsText: totals, activityRatio: act);
	}

	local Function is pushIoSample(String is dev, Float is readMb, Float is writeMb){
		local Array of Float is rHist: readHistByDev:get(key: dev, default: Array());
		local Array of Float is wHist: writeHistByDev:get(key: dev, default: Array());
		local Int is cap: winCtrl:sampleCap();
		rHist:add(item: readMb);
		wHist:add(item: writeMb);
		MetricMath:trimFloatHist(arr: rHist, cap: cap);
		MetricMath:trimFloatHist(arr: wHist, cap: cap);
		readHistByDev:set(key: dev, value: rHist);
		writeHistByDev:set(key: dev, value: wHist);
	}

	local Function of [String: DiskIoRow] is buildIoRows(
		Array of DiskIoStats is ios,
		Int is elapsedMs,
		[String: DiskIoStats] is nextIoByDev,
		Array of Int is totals
	){
		local [String: DiskIoRow] is ioRowsByDev: ();
		local Int is totalReadTenths: 0;
		local Int is totalWriteTenths: 0;
		times ios:length() { (Int is i)
			local DiskIoStats is st: ios:get(index: i);
			nextIoByDev:set(key: st:device, value: st);
			local Int is readTenths: 0;
			local Int is writeTenths: 0;
			local Int is iops: 0;
			local Float is actRatio: 0.0;
			if { elapsedMs > 0 && prevDiskIoByDev:has(key: st:device) } then {
				local DiskIoStats is prev: prevDiskIoByDev:get(key: st:device, default: st);
				readTenths: MetricMath:byteRateTenths(deltaBytes: st:readBytes - prev:readBytes, elapsedMs: elapsedMs);
				writeTenths: MetricMath:byteRateTenths(deltaBytes: st:writeBytes - prev:writeBytes, elapsedMs: elapsedMs);
				totalReadTenths: totalReadTenths + readTenths;
				totalWriteTenths: totalWriteTenths + writeTenths;
				local Int is dOps: (st:reads - prev:reads) + (st:writes - prev:writes);
				local Int is dIoMs: st:ioMs - prev:ioMs;
				if { dOps > 0 } then { iops: (dOps * 1000) / elapsedMs; }
				if { dIoMs > 0 } then {
					actRatio: (dIoMs as Float) / (elapsedMs as Float);
					if { actRatio > 1.0 } then { actRatio: 1.0; }
				}
			}
			pushIoSample(dev: st:device, readMb: (readTenths as Float) / 10.0, writeMb: (writeTenths as Float) / 10.0);
			local DiskIoRow is row: (
				device: st:device,
				heading: "{{MonitorLabels:IO}} ({{st:device}})",
				ratesText: "R {{FormatUtil:formatRateMb(tenths: readTenths)}} · W {{FormatUtil:formatRateMb(tenths: writeTenths)}} · {{iops}} IOPS",
				totalsText: "Total: {{FormatUtil:formatGbFromBytes(bytes: st:readBytes)}} read · {{FormatUtil:formatGbFromBytes(bytes: st:writeBytes)}} written",
				activityRatio: actRatio
			);
			ioRowsByDev:set(key: st:device, value: row);
		}
		totals:set(index: 0, item: totalReadTenths);
		totals:set(index: 1, item: totalWriteTenths);
		return ioRowsByDev;
	}

	## Updates physical disk groups, per-partition gauges/I/O line charts, unmounted list, and summary footer.
	Function is applySnapshot(DiskSnapshot is snap){
		lastSnap: snap;
		local Int is elapsedMs: MetricMath:elapsedMs(prevMs: prevDiskSampleMs, nowMs: snap:sampledAtMs());
		local [String: DiskIoStats] is nextIoByDev: ();
		local Array of DiskIoStats is ios: snap:ioStats();
		local Array of Int is totals: Array([0, 0]);
		local [String: DiskIoRow] is ioRowsByDev: buildIoRows(ios: ios, elapsedMs: elapsedMs, nextIoByDev: nextIoByDev, totals: totals);
		local Int is totalReadTenths: totals:get(index: 0, default: 0);
		local Int is totalWriteTenths: totals:get(index: 1, default: 0);

		local [String: Boolean] is matchedDevs: ();
		local [String: DiskVolumeRow] is nextVolByMount: ();
		local [String] is nextVolOrder: [];
		local [DiskVolumeRow] is volRows: [];
		local [String] is nextGroupOrder: [];
		local [String: String] is groupTitles: ();
		local [String: [DiskVolumeRow]] is groupParts: ();
		local [String: UnmountedPartitionRow] is nextUnmountedByDev: ();
		local [String] is nextUnmountedOrder: [];
		local [UnmountedPartitionRow] is unmountedRows: [];
		local Int is totalBytesSum: 0;
		local Int is usedBytesSum: 0;
		local Int is mountedCount: 0;
		local Array of DiskPartition is parts: snap:partitions();
		times parts:length() { (Int is i)
			local DiskPartition is p: parts:get(index: i);
			local String is devKey: matchIoDevice(partDev: p:device, parentDisk: p:parentDisk, ioByDev: ioRowsByDev);
			local Boolean is hasMatch: devKey:length() > 0;
			if { hasMatch } then { matchedDevs:set(key: devKey, value: true); }
			local DiskIoRow is io: if { hasMatch } then { ioRowsByDev:get(key: devKey, default: emptyIo) } else { emptyIo };
			if { p:mounted } then {
				mountedCount: mountedCount + 1;
				totalBytesSum: totalBytesSum + p:totalBytes;
				usedBytesSum: usedBytesSum + p:usedBytes;
				local DiskVolumeRow is vr: upsertVolumeRow(p: p, hasIo: hasMatch, io: io);
				nextVolByMount:set(key: p:mount, value: vr);
				nextVolOrder:push(item: p:mount);
				volRows:push(item: vr);
				local String is gKey: diskKeyFor(p: p);
				matchedDevs:set(key: gKey, value: true);
				if { !groupParts:has(key: gKey) } then {
					nextGroupOrder:push(item: gKey);
					groupTitles:set(key: gKey, value: formatDiskTitle(diskKey: gKey, p: p));
					groupParts:set(key: gKey, value: []);
				}
				local [DiskVolumeRow] is gList: groupParts:get(key: gKey, default: []);
				gList:push(item: vr);
				groupParts:set(key: gKey, value: gList);
			} else {
				local UnmountedPartitionRow is ur: upsertUnmountedRow(p: p, hasIo: hasMatch, io: io);
				nextUnmountedByDev:set(key: p:device, value: ur);
				nextUnmountedOrder:push(item: p:device);
				unmountedRows:push(item: ur);
				if { p:parentDisk:length() > 0 } then { matchedDevs:set(key: p:parentDisk, value: true); }
			}
		}

		local [String: DiskGroupRow] is nextGroupByKey: ();
		local [DiskGroupRow] is groupRows: [];
		times nextGroupOrder:length() { (Int is i)
			local String is gKey: nextGroupOrder:get(index: i, default: '');
			local DiskGroupRow is gr: upsertGroupRow(
				key: gKey,
				title: groupTitles:get(key: gKey, default: gKey),
				rows: groupParts:get(key: gKey, default: [])
			);
			nextGroupByKey:set(key: gKey, value: gr);
			groupRows:push(item: gr);
		}

		local [String: DiskIoRow] is nextUnmatchedByDev: ();
		local [String] is nextUnmatchedOrder: [];
		local [DiskIoRow] is unmatched: [];
		times ios:length() { (Int is i)
			local String is dev: ios:get(index: i):device;
			if { !matchedDevs:has(key: dev) } then {
				local DiskIoRow is rawIo: ioRowsByDev:get(key: dev, default: emptyIo);
				local DiskIoRow is row: upsertIoRow(
					dev: dev, heading: rawIo:heading:current(), rates: rawIo:ratesText:current(),
					totals: rawIo:totalsText:current(), act: rawIo:activityRatio:current()
				);
				nextUnmatchedByDev:set(key: dev, value: row);
				nextUnmatchedOrder:push(item: dev);
				unmatched:push(item: row);
			}
		}

		local Boolean is volChanged: !sameOrder(a: nextVolOrder, b: lastVolOrder);
		local Boolean is groupChanged: !sameOrder(a: nextGroupOrder, b: lastGroupOrder);
		local Boolean is unmountedChanged: !sameOrder(a: nextUnmountedOrder, b: lastUnmountedOrder);
		local Boolean is unmatchedChanged: !sameOrder(a: nextUnmatchedOrder, b: lastUnmatchedOrder);
		volByMount: nextVolByMount;
		lastVolOrder: nextVolOrder;
		groupByKey: nextGroupByKey;
		lastGroupOrder: nextGroupOrder;
		unmountedByDev: nextUnmountedByDev;
		lastUnmountedOrder: nextUnmountedOrder;
		unmatchedByDev: nextUnmatchedByDev;
		lastUnmatchedOrder: nextUnmatchedOrder;
		prevDiskIoByDev: nextIoByDev;
		prevDiskSampleMs: snap:sampledAtMs();
		if { volChanged } then { volumes:emit(value: volRows); }
		if { groupChanged } then { diskGroups:emit(value: groupRows); }
		if { unmountedChanged } then { unmountedPartitions:emit(value: unmountedRows); }
		hasUnmountedPartitions:emit(value: unmountedRows:length() > 0);
		if { unmatchedChanged } then { unmatchedIo:emit(value: unmatched); }
		hasUnmatchedIo:emit(value: unmatched:length() > 0);

		local String is volWord: FormatUtil:pluralize(count: mountedCount, singular: 'volume', plural: 'volumes');
		local String is sumText: "{{mountedCount}} {{volWord}} · {{FormatUtil:formatGbFromBytes(bytes: usedBytesSum)}} / {{FormatUtil:formatGbFromBytes(bytes: totalBytesSum)}}";
		if { hasDiskIo } then {
			sumText: "{{sumText}} · R {{FormatUtil:formatRateMb(tenths: totalReadTenths)}} · W {{FormatUtil:formatRateMb(tenths: totalWriteTenths)}}";
		}
		summary:emit(value: sumText);
	}
}
