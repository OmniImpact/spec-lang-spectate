#! Package specLangSpectate:util
#! Shared formatting and parsing helpers for process and disk metrics.

## Stateless helpers for byte/rate/percentage formatting and positive integer parsing.
Class is FormatUtil{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	## Formats tenths of a unit (`250` -> `'25.0'`), clamping negatives to `'0.0'`.
	##
	## @param tenths: Value scaled by 10 (e.g. `250` for `25.0`).
	## @return: Decimal string with one fractional digit.
	held Function of String is formatTenths(Int is tenths){
		local Int is t: if { tenths < 0 } then { 0 } else { tenths };
		local Int is whole: t / 10;
		local Int is frac: t % 10;
		return "{{whole}}.{{frac}}";
	}

	## Formats [bytes] in GiB with one decimal place (`'12.5 GB'`).
	##
	## @param bytes: Byte count (negative values are clamped to `0`).
	## @return: Human-readable GiB string labeled `'GB'`.
	held Function of String is formatGbFromBytes(Int is bytes){
		local Int is b: if { bytes < 0 } then { 0 } else { bytes };
		local Int is gb: b / 1073741824;
		local Int is tenths: ((b % 1073741824) * 10) / 1073741824;
		return "{{gb}}.{{tenths}} GB";
	}

	## Formats [kb] (KiB) in GiB with one decimal place (`'1.5 GB'`).
	##
	## @param kb: Size in KiB (negative values are clamped to `0`).
	## @return: Human-readable GiB string labeled `'GB'`.
	held Function of String is formatGbFromKb(Int is kb){
		local Int is safeKb: if { kb < 0 } then { 0 } else { kb };
		return FormatUtil:formatGbFromBytes(bytes: safeKb * 1024);
	}

	## Formats [kb] (KiB) in GiB, omitting `.0` on whole numbers (`'8 GB'`, `'1.3 GB'`).
	##
	## @param kb: Size in KiB (negative values are clamped to `0`).
	## @return: Compact GiB string labeled `'GB'`.
	held Function of String is formatGbCompactFromKb(Int is kb){
		local Int is b: if { kb < 0 } then { 0 } else { kb * 1024 };
		local Int is gb: b / 1073741824;
		local Int is tenths: ((b % 1073741824) * 10) / 1073741824;
		if { tenths == 0 } then { return "{{gb}} GB"; }
		return "{{gb}}.{{tenths}} GB";
	}

	## Formats a duration in whole seconds as a compact uptime string (e.g. `'2d 4h 15m'`).
	##
	## @param seconds: Elapsed uptime in seconds (negative values are clamped to `0`).
	## @return: Human-readable uptime string.
	held Function of String is formatUptime(Int is seconds){
		local Int is s: if { seconds < 0 } then { 0 } else { seconds };
		local Int is days: s / 86400;
		local Int is hours: (s % 86400) / 3600;
		local Int is mins: (s % 3600) / 60;
		local Int is secs: s % 60;
		if { days > 0 } then { return "{{days}}d {{hours}}h {{mins}}m"; }
		if { hours > 0 } then { return "{{hours}}h {{mins}}m {{secs}}s"; }
		if { mins > 0 } then { return "{{mins}}m {{secs}}s"; }
		return "{{secs}}s";
	}

	## Formats [kb] (KiB) as `'X.Y GB'` when `>= 1048576`, `'X.Y MB'` when `>= 1024`, otherwise `'X KB'`.
	##
	## @param kb: Size in KiB.
	## @return: Formatted memory string (`'0 KB'` when `<= 0`).
	held Function of String is formatMemoryKb(Int is kb){
		if { kb <= 0 } then { return '0 KB'; }
		if { kb >= 1048576 } then {
			return FormatUtil:formatGbFromKb(kb: kb);
		}
		if { kb >= 1024 } then {
			local Int is mb: kb / 1024;
			local Int is tenths: ((kb % 1024) * 10) / 1024;
			return "{{mb}}.{{tenths}} MB";
		}
		return "{{kb}} KB";
	}

	## Formats tenths of MB/s (`105` -> `'10.5 MB/s'`).
	##
	## @param tenths: Throughput in tenths of MB/s.
	## @return: Formatted throughput string.
	held Function of String is formatRateMb(Int is tenths){
		return "{{FormatUtil:formatTenths(tenths: tenths)}} MB/s";
	}

	## Parses a signed decimal integer string (trimming surrounding whitespace).
	##
	## @param s: Raw numeric token (e.g. POSIX/macOS nice value `'-5'`).
	## @return: Parsed signed integer, or `0` if empty or non-numeric.
	held Function of Int is parseInt(String is s){
		local String is trimmed: s:trim();
		local Int is n: trimmed:length();
		if { n == 0 } then { return 0; }
		local Boolean is neg: trimmed:startsWith(prefix: '-');
		local Int is start: if({ neg }, { 1 }, { 0 });
		local Int is val: 0;
		local Int is i: start;
		while { i < n } {
			local Int is b: trimmed:byteAt(index: i, default: 0);
			if { b >= 48 && b <= 57 } then {
				val: val * 10 + (b - 48);
			}
			i++;
		}
		return if({ neg }, { -val }, { val });
	}

	## Parses an unsigned decimal integer string, ignoring non-digit characters.
	##
	## @param s: Raw text token (e.g. from `/proc/stat`).
	## @return: Parsed non-negative integer, or `0` if no digits are present.
	held Function of Int is parseUInt(String is s){
		local Int is val: 0;
		local Int is n: s:length();
		local Int is i: 0;
		while { i < n } {
			local Int is b: s:byteAt(index: i, default: 0);
			if { b >= 48 && b <= 57 } then {
				val: val * 10 + (b - 48);
			}
			i++;
		}
		return val;
	}

	## Parses a positive decimal integer string (trimming surrounding whitespace).
	##
	## @param raw: Raw user or row-key string.
	## @return: Parsed positive integer (`> 0`).
	## @fallback: Returns `-1` when empty, non-numeric, or `<= 0`.
	held Function of Int is parsePositiveInt(String is raw){
		local String is trimmed: raw:trim();
		local Int is val: 0;
		local Int is n: trimmed:length();
		if { n == 0 } then { return -1; }
		local Int is i: 0;
		while { i < n } {
			local Int is b: trimmed:byteAt(index: i, default: 0);
			if { b < 48 || b > 57 } then { return -1; }
			val: val * 10 + (b - 48);
			i++;
		}
		return if { val > 0 } then { val } else { -1 };
	}

	## Parses a positive decimal PID string.
	##
	## @param raw: Raw PID string.
	## @return: Parsed positive PID (`> 0`).
	## @fallback: Returns `-1` on invalid or non-positive input.
	held Function of Int is parsePid(String is raw){
		return FormatUtil:parsePositiveInt(raw: raw);
	}
}
