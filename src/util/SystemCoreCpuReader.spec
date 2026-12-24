#! Package specLangSpectate:util
#! Live [ICoreCpuProvider] adapter reading cumulative per-core counters from `/proc/stat` on Linux.

## Implements [ICoreCpuProvider] for Activity Monitor charts.
Class of ICoreCpuProvider is SystemCoreCpuReader{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [as File(), as Process(), as Time()]],
		['specLangSpectate', 'coordinator', 'interfaces', ICoreCpuProvider],
		['specLangSpectate', 'model', CoreCpuSnapshot],
		['specLangSpectate', 'util', FormatUtil]
	];

	local Function of Array of String is splitNonEmpty(String is line){
		local Array of String is raw: line:split(delimiter: ' ');
		local Array of String is out: Array();
		times raw:length() { (Int is i)
			local String is tok: raw:get(index: i, default: '');
			if { tok:length() > 0 } then { out:add(item: tok); }
		}
		return out;
	}

	## Samples per-core `(total, idle)` tick counters (returns empty arrays on non-Linux).
	##
	## @return: Per-core cumulative tick snapshot with monotonic timestamp.
	replace Function of CoreCpuSnapshot is sample(){
		local Int is nowMs: Time:monotonicMs();
		local Array of Int is totals: Array();
		local Array of Int is idles: Array();
		if { !Process:isLinux } then {
			return CoreCpuSnapshot(coreTotals: totals, coreIdles: idles, sampledAtMs: nowMs);
		}
		local String is raw: File:fileRead(path: '/proc/stat', default: '');
		local Array of String is lines: raw:split(delimiter: "\n");
		times lines:length() { (Int is i)
			local String is line: lines:get(index: i, default: '');
			if { line:startsWith(prefix: 'cpu') && line:length() > 3 } then {
				local Int is b3: line:byteAt(index: 3, default: 0);
				if { b3 >= 48 && b3 <= 57 } then {
					local Array of String is f: splitNonEmpty(line: line);
					if { f:length() >= 5 } then {
						# Cap at column 8 (steal): Linux already includes guest/guest_nice (9..10) in user/nice.
						local Int is colLimit: if { f:length() < 9 } then { f:length() } else { 9 };
						local Int is total: 0;
						local Int is k: 1;
						while { k < colLimit } {
							total: total + FormatUtil:parseUInt(s: f:get(index: k, default: '0'));
							k++;
						}
						local Int is idle: FormatUtil:parseUInt(s: f:get(index: 4, default: '0'));
						if { f:length() >= 6 } then {
							idle: idle + FormatUtil:parseUInt(s: f:get(index: 5, default: '0'));
						}
						totals:add(item: total);
						idles:add(item: idle);
					}
				}
			}
		}
		return CoreCpuSnapshot(coreTotals: totals, coreIdles: idles, sampledAtMs: nowMs);
	}
}
