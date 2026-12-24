#! Package specLangSpectate:util
#! Shared formatting and parsing helpers for process and disk metrics.

## Stateless helpers for byte/rate/percentage formatting and PID parsing.
Class is FormatUtil{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	## Formats tenths of a unit (`250` -> `'25.0'`), clamping negatives to `'0.0'`.
	held Function of String is formatTenths(Int is tenths){
		local Int is t: if({ tenths < 0 }, { 0 }, { tenths });
		local Int is whole: t / 10;
		local Int is frac: t % 10;
		return "{{whole}}.{{frac}}";
	}

	## Formats [bytes] in GiB with one decimal place (`'12.5 GB'`).
	held Function of String is formatGbFromBytes(Int is bytes){
		local Int is b: if({ bytes < 0 }, { 0 }, { bytes });
		local Int is gb: b / 1073741824;
		local Int is tenths: ((b % 1073741824) * 10) / 1073741824;
		return "{{gb}}.{{tenths}} GB";
	}

	## Formats [kb] (KiB) in GiB with one decimal place (`'1.5 GB'`).
	held Function of String is formatGbFromKb(Int is kb){
		local Int is safeKb: if({ kb < 0 }, { 0 }, { kb });
		return FormatUtil:formatGbFromBytes(bytes: safeKb * 1024);
	}

	## Formats [kb] (KiB) as `'X.Y MB'` when `>= 1024`, otherwise `'X KB'`.
	held Function of String is formatMemoryKb(Int is kb){
		if { kb <= 0 } then { return '0 KB'; }
		if { kb >= 1024 } then {
			local Int is mb: kb / 1024;
			local Int is tenths: ((kb % 1024) * 10) / 1024;
			return "{{mb}}.{{tenths}} MB";
		}
		return "{{kb}} KB";
	}

	## Formats tenths of MB/s (`105` -> `'10.5 MB/s'`).
	held Function of String is formatRateMb(Int is tenths){
		return "{{FormatUtil:formatTenths(tenths: tenths)}} MB/s";
	}

	## Parses an unsigned decimal integer string, ignoring non-digit characters.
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

	## Parses a positive decimal integer string, returning `-1` on invalid input.
	held Function of Int is parsePositiveInt(String is raw){
		local Int is val: 0;
		local Int is n: raw:length();
		if { n == 0 } then { return -1; }
		local Int is i: 0;
		while { i < n } {
			local Int is b: raw:byteAt(index: i, default: 0);
			if { b < 48 || b > 57 } then { return -1; }
			val: val * 10 + (b - 48);
			i++;
		}
		return if({ val > 0 }, { val }, { -1 });
	}

	## Parses a positive decimal PID string, returning `-1` on invalid input.
	held Function of Int is parsePid(String is raw){
		return FormatUtil:parsePositiveInt(raw: raw);
	}
}
