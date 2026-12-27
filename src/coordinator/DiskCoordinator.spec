#! Package specLangSpectate:coordinator
#! Coordinator managing disk partition usage, I/O deltas, and partition-to-device matching.

## Implementation of [IDiskCoordinator].
Class of IDiskCoordinator is DiskCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, ListEmitter, TextEmitter]],
		['base', 'struct', [Array, Map]],
		['base', 'sys', [DiskIoStats, DiskPartition]],
		['specLangSpectate', 'coordinator', 'interfaces', [IClock, IDiskCoordinator, IDiskProvider]],
		['specLangSpectate', 'model', [DiskIoRow, DiskSnapshot, DiskVolumeRow]],
		['specLangSpectate', 'util', [FormatUtil, MetricMath, MonitorLabels]]
	];

	local IDiskProvider is diskProvider;
	local IClock is clock;
	replace ListEmitter of DiskVolumeRow is volumes: ();
	replace ListEmitter of DiskIoRow is unmatchedIo: ();
	replace BoolEmitter is hasUnmatchedIo: (initial: false);
	replace TextEmitter is summary: (initial: '');
	local Map[String, DiskIoStats] is prevDiskIoByDev: Map();
	local Int is prevDiskSampleMs: 0;
	local Boolean is hasDiskIo: false;

	## Initializes [DiskCoordinator] with [diskProvider] and [clock], sampling initial metrics.
	replace Function is init(IDiskProvider is diskProvider, IClock is clock){
		:diskProvider: diskProvider;
		:clock: clock;
		hasDiskIo: diskProvider:supportsIo();
		applySnapshot(snap: DiskCoordinator:sampleSnapshot(provider: diskProvider, clock: clock));
	}

	## Samples mounted partitions and block-device I/O counters via [provider] and [clock].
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
		if { trimmed:length() > 1 && trimmed:byteAt(index: trimmed:length() - 1, default: 0) == 112 } then {
			if { isAsciiDigit(b: trimmed:byteAt(index: trimmed:length() - 2, default: 0)) } then {
				return trimmed:substring(start: 0, end: trimmed:length() - 1);
			}
		}
		return trimmed;
	}

	local Function of String is matchIoDevice(String is partDev, Map[String, DiskIoRow] is ioByDev){
		local String is base: deviceBaseName(devPath: partDev);
		if { ioByDev:has(key: base) } then { return base; }
		local String is parent: stripTrailingDigits(s: base);
		if { parent:length() > 0 && ioByDev:has(key: parent) } then { return parent; }
		return '';
	}

	local Function of DiskVolumeRow is buildVolumeRow(DiskPartition is p, Boolean is hasIo, DiskIoRow is io){
		local String is usage: "{{FormatUtil:formatGbFromBytes(bytes: p:usedBytes)}} / {{FormatUtil:formatGbFromBytes(bytes: p:totalBytes)}} · {{FormatUtil:formatGbFromBytes(bytes: p:availBytes)}} free";
		return DiskVolumeRow(
			mount: p:mount,
			subtitle: "{{p:device}} · {{p:fsType}}",
			usageText: usage,
			usedRatio: p:usedRatio(),
			hasIo: hasIo,
			ioDevice: if { hasIo } then { io:device() } else { '' },
			ioHeading: if { hasIo } then { io:heading() } else { '' },
			ioRatesText: if { hasIo } then { io:ratesText() } else { '' },
			ioTotalsText: if { hasIo } then { io:totalsText() } else { '' },
			ioActivityRatio: if { hasIo } then { io:activityRatio() } else { 0.0 }
		);
	}

	## Updates volume cards (grouping matching I/O with each partition) and summary footer.
	Function is applySnapshot(DiskSnapshot is snap){
		local Int is elapsedMs: MetricMath:elapsedMs(prevMs: prevDiskSampleMs, nowMs: snap:sampledAtMs());
		local Map[String, DiskIoStats] is nextIoByDev: Map();
		local Map[String, DiskIoRow] is ioRowsByDev: Map();
		local Int is totalReadTenths: 0;
		local Int is totalWriteTenths: 0;
		local Array of DiskIoStats is ios: snap:ioStats();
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
			local DiskIoRow is row: (
				device: st:device,
				heading: "{{MonitorLabels:IO}} ({{st:device}})",
				ratesText: "R {{FormatUtil:formatRateMb(tenths: readTenths)}} · W {{FormatUtil:formatRateMb(tenths: writeTenths)}} · {{iops}} IOPS",
				totalsText: "Total: {{FormatUtil:formatGbFromBytes(bytes: st:readBytes)}} read · {{FormatUtil:formatGbFromBytes(bytes: st:writeBytes)}} written",
				activityRatio: actRatio
			);
			ioRowsByDev:set(key: st:device, value: row);
		}

		local Map[String, Boolean] is matchedDevs: Map();
		local [DiskVolumeRow] is volRows: [];
		local Int is totalBytesSum: 0;
		local Int is usedBytesSum: 0;
		local Array of DiskPartition is parts: snap:partitions();
		times parts:length() { (Int is i)
			local DiskPartition is p: parts:get(index: i);
			totalBytesSum: totalBytesSum + p:totalBytes;
			usedBytesSum: usedBytesSum + p:usedBytes;
			local String is devKey: matchIoDevice(partDev: p:device, ioByDev: ioRowsByDev);
			local Boolean is hasMatch: devKey:length() > 0;
			if { hasMatch } then { matchedDevs:set(key: devKey, value: true); }
			local DiskIoRow is io: if { hasMatch } then { ioRowsByDev:get(key: devKey, default: DiskIoRow()) } else { DiskIoRow() };
			volRows:push(item: buildVolumeRow(p: p, hasIo: hasMatch, io: io));
		}

		local [DiskIoRow] is unmatched: [];
		times ios:length() { (Int is i)
			local String is dev: ios:get(index: i):device;
			if { !matchedDevs:has(key: dev) } then {
				unmatched:push(item: ioRowsByDev:get(key: dev, default: DiskIoRow()));
			}
		}

		prevDiskIoByDev: nextIoByDev;
		prevDiskSampleMs: snap:sampledAtMs();
		volumes:emit(value: volRows);
		unmatchedIo:emit(value: unmatched);
		hasUnmatchedIo:emit(value: unmatched:length() > 0);

		local String is volWord: FormatUtil:pluralize(count: parts:length(), singular: 'volume', plural: 'volumes');
		local String is sumText: "{{parts:length()}} {{volWord}} · {{FormatUtil:formatGbFromBytes(bytes: usedBytesSum)}} / {{FormatUtil:formatGbFromBytes(bytes: totalBytesSum)}}";
		if { hasDiskIo } then {
			sumText: "{{sumText}} · R {{FormatUtil:formatRateMb(tenths: totalReadTenths)}} · W {{FormatUtil:formatRateMb(tenths: totalWriteTenths)}}";
		}
		summary:emit(value: sumText);
	}
}
