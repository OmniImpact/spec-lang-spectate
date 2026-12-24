#! Package specLangSpectate:util
#! Case-insensitive substring and Levenshtein fuzzy matcher for process filtering.

## Matches processes by PID, user, or process name using substring and edit-distance checks.
Class is ProcessMatcher{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', ProcessInfo]
	];

	## Computes the Levenshtein edit distance between byte strings [a] and the first [bLen] bytes of [b].
	##
	## @param a: First byte string (typically lowercased query).
	## @param b: Second byte string (typically lowercased candidate).
	## @param bLen: Optional prefix length cap for [b] (`-1` compares the full string).
	## @return: Minimum single-byte edit distance.
	held Function of Int is distance(String is a, String is b, Int is bLen: -1){
		local Int is n: a:byteLength();
		local Int is rawM: b:byteLength();
		local Int is m: if { bLen >= 0 && bLen < rawM } then { bLen } else { rawM };
		if { n == 0 } then { return m; }
		if { m == 0 } then { return n; }
		local Array of Int is prev: Array();
		local Array of Int is curr: Array();
		local Int is j: 0;
		while { j <= m } {
			prev:add(item: j);
			curr:add(item: 0);
			j++;
		}
		local Int is i: 1;
		while { i <= n } {
			curr:set(index: 0, item: i);
			local Int is ca: a:byteAt(index: i - 1, default: 0);
			j: 1;
			while { j <= m } {
				local Int is cb: b:byteAt(index: j - 1, default: 0);
				local Int is cost: if { ca == cb } then { 0 } else { 1 };
				local Int is del: prev:get(index: j, default: 0) + 1;
				local Int is ins: curr:get(index: j - 1, default: 0) + 1;
				local Int is sub: prev:get(index: j - 1, default: 0) + cost;
				local Int is best: del;
				if { ins < best } then { best: ins; }
				if { sub < best } then { best: sub; }
				curr:set(index: j, item: best);
				j++;
			}
			local Array of Int is tmp: prev;
			prev: curr;
			curr: tmp;
			i++;
		}
		return prev:get(index: m, default: 0);
	}

	local held Function of Int is maxDistanceFor(Int is qLen){
		if { qLen <= 1 } then { return 0; }
		if { qLen <= 3 } then { return 1; }
		if { qLen <= 6 } then { return 2; }
		return 3;
	}

	## Returns `true` when [proc] matches [query] via case-insensitive substring or fuzzy Levenshtein distance.
	##
	## @param proc: Process metadata entry to evaluate.
	## @param query: User-entered filter query (empty matches all processes).
	## @return: `true` if [proc] should remain visible.
	held Function of Boolean is matches(ProcessInfo is proc, String is query){
		local String is q: query:trim():toLower();
		if { q:length() == 0 } then { return true; }
		local String is name: proc:name:toLower();
		if { name:contains(needle: q) } then { return true; }
		local String is pidStr: proc:pid as String;
		if { pidStr:contains(needle: q) } then { return true; }
		if { proc:user:toLower():contains(needle: q) } then { return true; }
		local Int is maxDist: ProcessMatcher:maxDistanceFor(qLen: q:byteLength());
		if { maxDist <= 0 } then { return false; }
		if { ProcessMatcher:distance(a: q, b: name) <= maxDist } then { return true; }
		# Also check a prefix window of matching length so partial typos match long names.
		local Int is qLen: q:byteLength();
		if { name:byteLength() > qLen } then {
			if { ProcessMatcher:distance(a: q, b: name, bLen: qLen) <= maxDist } then { return true; }
		}
		return false;
	}
}
