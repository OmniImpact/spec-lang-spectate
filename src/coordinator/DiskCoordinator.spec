#! Package specLangSpectate:coordinator
#! Coordinator managing disk partition usage, I/O deltas, and partition-to-device matching.

## Implementation of [IDiskCoordinator].
Class of IDiskCoordinator is DiskCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, ListEmitter, TextEmitter]],
		['base', 'struct', [Array, Map]],
		['base', 'sys', [DiskIoStats, DiskPartition, as Time()]],
		['specLangSpectate', 'coordinator', 'interfaces', [IDiskCoordinator, IDiskProvider]],
		['specLangSpectate', 'model', [DiskIoRow, DiskSnapshot, DiskVolumeRow]],
		['specLangSpectate', 'util', [FormatUtil, MonitorLabels]]
	];

	local IDiskProvider is diskProvider;
	local ListEmitter of DiskVolumeRow is volumesEm: ();
	local ListEmitter of DiskIoRow is unmatchedIoEm: ();
	local BoolEmitter is hasUnmatchedIoEm: (initial: false);
	local TextEmitter is summaryEm: (initial: '');
	local Map[String, DiskIoStats] is prevDiskIoByDev: Map();
	local Int is prevDiskSampleMs: 0;
	local Boolean is hasDiskIo: false;

	## Initializes [DiskCoordinator] with [diskProvider] and samples initial disk metrics.
	##
	## @param diskProvider: Outbound storage and I/O telemetry port.
	replace Function is init(IDiskProvider is diskProvider){
		:diskProvider: diskProvider;
		hasDiskIo: diskProvider:supportsIo();
		applySnapshot(snap: DiskCoordinator:sampleSnapshot(provider: diskProvider));
	}

	## Samples mounted partitions and block-device I/O counters via [provider].
	##
	## @param provider: Outbound storage telemetry port.
	## @return: Thread-safe [DiskSnapshot] with monotonic timestamp.
	held Function of DiskSnapshot is sampleSnapshot(IDiskProvider is provider){
		local Int is nowMs: Time:monotonicMs();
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
		# Handle nvme0n1p2 -> nvme0n1 (strip trailing 'p' when preceded by a digit).
		if { trimmed:length() > 1 && trimmed:byteAt(index: trimmed:length() - 1, default: 0) == 112 } then {
			if { isAsciiDigit(b: trimmed:byteAt(index: trimmed:length() - 2, default: 0)) } then {
				return trimmed:substring(start: 0, end: trimmed:length() - 1);
			}
		}
		return trimmed;
	}

	local Function of DiskIoRow is formatIoRow(DiskIoStats is st, Int is elapsedMs){
		local Int is readTenths: 0;
		local Int is writeTenths: 0;
		local Int is iops: 0;
		local Float is actRatio: 0.0;
		if { elapsedMs > 0 && prevDiskIoByDev:has(key: st:device) } then {
			local DiskIoStats is prev: prevDiskIoByDev:get(key: st:device, default: st);
			local Int is dRead: st:readBytes - prev:readBytes;
			local Int is dWrite: st:writeBytes - prev:writeBytes;
			local Int is dOps: (st:reads - prev:reads) + (st:writes - prev:writes);
			local Int is dIoMs: st:ioMs - prev:ioMs;
			if { dRead > 0 } then { readTenths: (dRead * 10000) / (elapsedMs * 1048576); }
			if { dWrite > 0 } then { writeTenths: (dWrite * 10000) / (elapsedMs * 1048576); }
			if { dOps > 0 } then { iops: (dOps * 1000) / elapsedMs; }
			if { dIoMs > 0 } then {
				actRatio: (dIoMs as Float) / (elapsedMs as Float);
				if { actRatio > 1.0 } then { actRatio: 1.0; }
			}
		}
		local String is rStr: FormatUtil:formatRateMb(tenths: readTenths);
		local String is wStr: FormatUtil:formatRateMb(tenths: writeTenths);
		local String is totR: FormatUtil:formatGbFromBytes(bytes: st:readBytes);
		local String is totW: FormatUtil:formatGbFromBytes(bytes: st:writeBytes);
		return DiskIoRow(
			device: st:device,
			heading: "{{MonitorLabels:IO}} ({{st:device}})",
			ratesText: "R {{rStr}} · W {{wStr}} · {{iops}} IOPS",
			totalsText: "Total: {{totR}} read · {{totW}} written",
			activityRatio: actRatio
		);
	}

	local Function of String is matchIoDevice(String is partDev, Map[String, DiskIoRow] is ioByDev){
		local String is base: deviceBaseName(devPath: partDev);
		if { ioByDev:has(key: base) } then { return base; }
		local String is parent: stripTrailingDigits(s: base);
		if { parent:length() > 0 && ioByDev:has(key: parent) } then { return parent; }
		return '';
	}

	## Updates volume cards (grouping matching I/O with each partition) and summary footer.
	##
	## @param snap: Latest disk partition and block-device I/O snapshot.
	Function is applySnapshot(DiskSnapshot is snap){
		local Int is elapsedMs: if({ prevDiskSampleMs > 0 && snap:sampledAtMs > prevDiskSampleMs }, { snap:sampledAtMs - prevDiskSampleMs }, { 0 });
		local Map[String, DiskIoStats] is nextIoByDev: Map();
		local Map[String, DiskIoRow] is ioRowsByDev: Map();
		local Int is totalReadTenths: 0;
		local Int is totalWriteTenths: 0;
		times snap:ioStats:length() { (Int is i)
			local DiskIoStats is st: snap:ioStats:get(index: i);
			nextIoByDev:set(key: st:device, value: st);
			local DiskIoRow is row: formatIoRow(st: st, elapsedMs: elapsedMs);
			ioRowsByDev:set(key: st:device, value: row);
			if { elapsedMs > 0 && prevDiskIoByDev:has(key: st:device) } then {
				local DiskIoStats is prev: prevDiskIoByDev:get(key: st:device, default: st);
				local Int is dRead: st:readBytes - prev:readBytes;
				local Int is dWrite: st:writeBytes - prev:writeBytes;
				if { dRead > 0 } then { totalReadTenths: totalReadTenths + (dRead * 10000) / (elapsedMs * 1048576); }
				if { dWrite > 0 } then { totalWriteTenths: totalWriteTenths + (dWrite * 10000) / (elapsedMs * 1048576); }
			}
		}

		local Map[String, Boolean] is matchedDevs: Map();
		local [DiskVolumeRow] is volRows: [];
		local Int is totalBytesSum: 0;
		local Int is usedBytesSum: 0;
		times snap:partitions:length() { (Int is i)
			local DiskPartition is p: snap:partitions:get(index: i);
			totalBytesSum: totalBytesSum + p:totalBytes;
			usedBytesSum: usedBytesSum + p:usedBytes;
			local String is usage: "{{FormatUtil:formatGbFromBytes(bytes: p:usedBytes)}} / {{FormatUtil:formatGbFromBytes(bytes: p:totalBytes)}} · {{FormatUtil:formatGbFromBytes(bytes: p:availBytes)}} free";
			local String is devKey: matchIoDevice(partDev: p:device, ioByDev: ioRowsByDev);
			if { devKey:length() > 0 } then {
				matchedDevs:set(key: devKey, value: true);
				local DiskIoRow is io: ioRowsByDev:get(key: devKey, default: DiskIoRow());
				volRows:push(item: DiskVolumeRow(
					mount: p:mount,
					subtitle: "{{p:device}} · {{p:fsType}}",
					usageText: usage,
					usedRatio: p:usedRatio(),
					hasIo: true,
					ioDevice: io:device,
					ioHeading: io:heading,
					ioRatesText: io:ratesText,
					ioTotalsText: io:totalsText,
					ioActivityRatio: io:activityRatio
				));
			} else {
				volRows:push(item: DiskVolumeRow(
					mount: p:mount,
					subtitle: "{{p:device}} · {{p:fsType}}",
					usageText: usage,
					usedRatio: p:usedRatio()
				));
			}
		}

		local [DiskIoRow] is unmatched: [];
		times snap:ioStats:length() { (Int is i)
			local String is dev: snap:ioStats:get(index: i):device;
			if { !matchedDevs:has(key: dev) } then {
				unmatched:push(item: ioRowsByDev:get(key: dev, default: DiskIoRow()));
			}
		}

		prevDiskIoByDev: nextIoByDev;
		prevDiskSampleMs: snap:sampledAtMs;
		volumesEm:emit(value: volRows);
		unmatchedIoEm:emit(value: unmatched);
		hasUnmatchedIoEm:emit(value: unmatched:length() > 0);

		local String is volWord: if({ snap:partitions:length() == 1 }, { 'volume' }, { 'volumes' });
		local String is sumText: "{{snap:partitions:length()}} {{volWord}} · {{FormatUtil:formatGbFromBytes(bytes: usedBytesSum)}} / {{FormatUtil:formatGbFromBytes(bytes: totalBytesSum)}}";
		if { hasDiskIo } then {
			local String is rSum: FormatUtil:formatRateMb(tenths: totalReadTenths);
			local String is wSum: FormatUtil:formatRateMb(tenths: totalWriteTenths);
			sumText: "{{sumText}} · R {{rSum}} · W {{wSum}}";
		}
		summaryEm:emit(value: sumText);
	}

	replace Function of ListEmitter of DiskVolumeRow is volumes(){ volumesEm }
	replace Function of ListEmitter of DiskIoRow is unmatchedIo(){ unmatchedIoEm }
	replace Function of BoolEmitter is hasUnmatchedIo(){ hasUnmatchedIoEm }
	replace Function of TextEmitter is summary(){ summaryEm }
}
