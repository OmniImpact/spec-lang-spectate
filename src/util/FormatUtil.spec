#! Package specLangSpectate:util
#! Shared formatting and parsing helpers for process, disk, activity, and network metrics.

## Stateless helpers for byte/rate/temperature/frequency formatting and strict integer parsing.
Class is FormatUtil{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	## Formats tenths of a unit (`250` -> `'25.0'`), clamping negatives to `'0.0'`.
	held Function of String is formatTenths(Int is tenths){
		local Int is t: if { tenths < 0 } then { 0 } else { tenths };
		local Int is whole: t / 10;
		local Int is frac: t % 10;
		return "{{whole}}.{{frac}}";
	}

	## Formats [bytes] in GiB with one decimal place (`'12.5 GB'`).
	held Function of String is formatGbFromBytes(Int is bytes){
		local Int is b: if { bytes < 0 } then { 0 } else { bytes };
		local Int is gb: b / 1073741824;
		local Int is tenths: ((b % 1073741824) * 10) / 1073741824;
		return "{{gb}}.{{tenths}} GB";
	}

	## Formats [kb] (KiB) in GiB with one decimal place (`'1.5 GB'`).
	held Function of String is formatGbFromKb(Int is kb){
		local Int is safeKb: if { kb < 0 } then { 0 } else { kb };
		return FormatUtil:formatGbFromBytes(bytes: safeKb * 1024);
	}

	## Formats [kb] (KiB) in GiB, omitting `.0` on whole numbers (`'8 GB'`, `'1.3 GB'`).
	held Function of String is formatGbCompactFromKb(Int is kb){
		local Int is b: if { kb < 0 } then { 0 } else { kb * 1024 };
		local Int is gb: b / 1073741824;
		local Int is tenths: ((b % 1073741824) * 10) / 1073741824;
		if { tenths == 0 } then { return "{{gb}} GB"; }
		return "{{gb}}.{{tenths}} GB";
	}

	## Formats [mb] (MiB) in GiB with one decimal place (`'1.5 GB'`).
	held Function of String is formatGbFromMb(Int is mb){
		local Int is safeMb: if { mb < 0 } then { 0 } else { mb };
		local Int is gb: safeMb / 1024;
		local Int is tenths: ((safeMb % 1024) * 10) / 1024;
		return "{{gb}}.{{tenths}} GB";
	}

	## Formats [tempC] in Celsius or Fahrenheit with one decimal place (`'65.2°C'` / `'149.4°F'`).
	held Function of String is formatTemp(Float is tempC, Boolean is useFahrenheit){
		if { tempC < 0.0 } then { return '--'; }
		local Float is disp: if { useFahrenheit } then { tempC * 1.8 + 32.0 } else { tempC };
		local Int is tenths: (disp * 10.0 + 0.5) as Int;
		local String is unit: if { useFahrenheit } then { '°F' } else { '°C' };
		return "{{FormatUtil:formatTenths(tenths: tenths)}}{{unit}}";
	}

	## Formats CPU frequency [mhz] as `'3.45 GHz'`, or [fallback] when unavailable.
	held Function of String is formatFreqGhz(Int is mhz, String is fallback){
		if { mhz <= 0 } then { return fallback; }
		local Int is ghz: mhz / 1000;
		local Int is hundredths: (mhz % 1000) / 10;
		local String is pad: if { hundredths < 10 } then { "0{{hundredths}}" } else { "{{hundredths}}" };
		return "{{ghz}}.{{pad}} GHz";
	}

	## Returns [singular] when [count] is `1`, otherwise [plural].
	held Function of String is pluralize(Int is count, String is singular, String is plural){
		if { count == 1 } then { return singular; }
		return plural;
	}

	## Formats a duration in whole seconds as a compact uptime string (e.g. `'2d 4h 15m'`).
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
	held Function of String is formatRateMb(Int is tenths){
		return "{{FormatUtil:formatTenths(tenths: tenths)}} MB/s";
	}

	## Parses a strict signed decimal integer string (returning [default] on invalid input).
	held Function of Int is parseInt(String is s, Int is default: 0){
		local String is trimmed: s:trim();
		local Int is n: trimmed:length();
		if { n == 0 } then { return default; }
		local Boolean is neg: trimmed:startsWith(prefix: '-');
		local Int is start: if({ neg }, { 1 }, { 0 });
		if { start >= n } then { return default; }
		local Int is val: 0;
		local Int is i: start;
		while { i < n } {
			local Int is b: trimmed:byteAt(index: i, default: 0);
			if { b < 48 || b > 57 } then { return default; }
			val: val * 10 + (b - 48);
			i++;
		}
		return if({ neg }, { -val }, { val });
	}

	## Parses a strict unsigned decimal integer string (returning [default] on invalid input).
	held Function of Int is parseUInt(String is s, Int is default: 0){
		local String is trimmed: s:trim();
		local Int is n: trimmed:length();
		if { n == 0 } then { return default; }
		local Int is val: 0;
		local Int is i: 0;
		while { i < n } {
			local Int is b: trimmed:byteAt(index: i, default: 0);
			if { b < 48 || b > 57 } then { return default; }
			val: val * 10 + (b - 48);
			i++;
		}
		return val;
	}

	## Parses a strict positive decimal integer string (returning [default] when invalid or `<= 0`).
	held Function of Int is parsePositiveInt(String is raw, Int is default: -1){
		local Int is val: FormatUtil:parseUInt(s: raw, default: -1);
		if { val > 0 } then { return val; }
		return default;
	}

	## Parses a strict positive decimal PID string (returning [default] when invalid or `<= 0`).
	held Function of Int is parsePid(String is raw, Int is default: -1){
		return FormatUtil:parsePositiveInt(raw: raw, default: default);
	}
}
