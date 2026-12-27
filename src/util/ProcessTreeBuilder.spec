#! Package specLangSpectate:util
#! Converts a flat snapshot of [ProcessInfo] entries into an immutable [ProcessTreeRow] forest.

## Builds a pure expandable [ProcessTreeRow] hierarchy from [ProcessInfo] parent/child IDs.
Class is ProcessTreeBuilder{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'struct', [Array, Map]],
		['base', 'sys', ProcessInfo],
		['specLangSpectate', 'model', ProcessTreeRow]
	];

	## Returns the direct child count for [pid] in [procs].
	held Function of Int is countDirectChildren(Array of ProcessInfo is procs, Int is pid){
		local Int is count: 0;
		times procs:length() { (Int is i)
			local ProcessInfo is p: procs:get(index: i);
			if { p:ppid == pid && p:pid != pid } then { count++; }
		}
		return count;
	}

	## Returns `[rootPid, ...all descendants]` using an iterative BFS traversal.
	held Function of Array of Int is collectSubtreePids(Array of ProcessInfo is procs, Int is rootPid){
		if { rootPid <= 0 } then { return Array(); }
		local Map[Int, Array of Int] is childrenByPpid: Map();
		times procs:length() { (Int is i)
			local ProcessInfo is p: procs:get(index: i);
			if { p:ppid > 0 && p:ppid != p:pid } then {
				if { !childrenByPpid:has(key: p:ppid) } then {
					childrenByPpid:set(key: p:ppid, value: Array());
				}
				childrenByPpid:get(key: p:ppid, default: Array()):add(item: p:pid);
			}
		}
		local Array of Int is result: Array([rootPid]);
		local Map[Int, Boolean] is visited: Map();
		visited:set(key: rootPid, value: true);
		local Int is head: 0;
		while { head < result:length() } {
			local Int is cur: result:get(index: head, default: 0);
			head++;
			if { childrenByPpid:has(key: cur) } then {
				local Array of Int is kids: childrenByPpid:get(key: cur, default: Array());
				times kids:length() { (Int is j)
					local Int is childPid: kids:get(index: j, default: 0);
					if { childPid > 0 && !visited:has(key: childPid) } then {
						visited:set(key: childPid, value: true);
						result:add(item: childPid);
					}
				}
			}
		}
		return result;
	}

	local held Function is pushUnvisitedKids(
		Map[Int, Array of Int] is childrenByPpid,
		Int is cur,
		Map[Int, Boolean] is inSet,
		Map[Int, Boolean] is visited,
		Array of Int is stack
	){
		if { !childrenByPpid:has(key: cur) } then { return; }
		local Array of Int is kids: childrenByPpid:get(key: cur, default: Array());
		times kids:length() { (Int is j)
			local Int is ch: kids:get(index: j, default: 0);
			if { inSet:has(key: ch) && !visited:has(key: ch) } then {
				visited:set(key: ch, value: true);
				stack:add(item: ch);
			}
		}
	}

	## Purely computes PID -> total descendant count from [childrenByPpid] and [allPids].
	held Function of Map[Int, Int] is descendantCounts(Map[Int, Array of Int] is childrenByPpid, Array of Int is allPids){
		local Array of Int is order: Array();
		local Array of Int is stack: Array();
		local Map[Int, Boolean] is inSet: Map();
		times allPids:length() { (Int is i)
			inSet:set(key: allPids:get(index: i, default: 0), value: true);
		}
		local Map[Int, Boolean] is visited: Map();
		times allPids:length() { (Int is i)
			local Int is pid: allPids:get(index: i, default: 0);
			if { !visited:has(key: pid) } then {
				visited:set(key: pid, value: true);
				stack:add(item: pid);
				while { stack:length() > 0 } {
					local Int is topIdx: stack:length() - 1;
					local Int is cur: stack:get(index: topIdx, default: 0);
					stack:removeAt(index: topIdx);
					order:add(item: cur);
					ProcessTreeBuilder:pushUnvisitedKids(
						childrenByPpid: childrenByPpid, cur: cur, inSet: inSet, visited: visited, stack: stack
					);
				}
			}
		}
		local Map[Int, Int] is descByPid: Map();
		local Int is k: order:length() - 1;
		while { k >= 0 } {
			local Int is pid: order:get(index: k, default: 0);
			local Int is total: 0;
			if { childrenByPpid:has(key: pid) } then {
				local Array of Int is kids: childrenByPpid:get(key: pid, default: Array());
				times kids:length() { (Int is j)
					local Int is ch: kids:get(index: j, default: 0);
					if { inSet:has(key: ch) } then {
						total: total + 1 + descByPid:get(key: ch, default: 0);
					}
				}
			}
			descByPid:set(key: pid, value: total);
			k: k - 1;
		}
		return descByPid;
	}

	## Builds immutable root [ProcessTreeRow]s with parent/child links and descendant badges.
	held Function of [ProcessTreeRow] is build(
		Array of ProcessInfo is procs,
		Map[String, Boolean] is collapsedIds: Map(),
		Map[String, Boolean] is inspectableByPid: Map()
	){
		local Map[Int, ProcessInfo] is byPid: Map();
		local Map[Int, Array of Int] is childrenByPpid: Map();
		local Array of Int is allPids: Array();
		times procs:length() { (Int is i)
			local ProcessInfo is p: procs:get(index: i);
			byPid:set(key: p:pid, value: p);
			allPids:add(item: p:pid);
		}
		local Array of Int is rootPids: Array();
		times procs:length() { (Int is i)
			local ProcessInfo is p: procs:get(index: i);
			if { p:ppid > 0 && p:ppid != p:pid && byPid:has(key: p:ppid) } then {
				if { !childrenByPpid:has(key: p:ppid) } then {
					childrenByPpid:set(key: p:ppid, value: Array());
				}
				childrenByPpid:get(key: p:ppid, default: Array()):add(item: p:pid);
			} else {
				rootPids:add(item: p:pid);
			}
		}
		local Map[Int, Int] is descByPid: ProcessTreeBuilder:descendantCounts(childrenByPpid: childrenByPpid, allPids: allPids);
		local Array of Int is order: Array();
		local Array of Int is stack: Array();
		local Map[Int, Boolean] is seen: Map();
		times rootPids:length() { (Int is i)
			local Int is rp: rootPids:get(index: i, default: 0);
			if { !seen:has(key: rp) } then { seen:set(key: rp, value: true); stack:add(item: rp); }
		}
		while { stack:length() > 0 } {
			local Int is top: stack:length() - 1;
			local Int is cur: stack:get(index: top, default: 0);
			stack:removeAt(index: top);
			order:add(item: cur);
			if { childrenByPpid:has(key: cur) } then {
				local Array of Int is kids: childrenByPpid:get(key: cur, default: Array());
				times kids:length() { (Int is j)
					local Int is ch: kids:get(index: j, default: 0);
					if { !seen:has(key: ch) } then { seen:set(key: ch, value: true); stack:add(item: ch); }
				}
			}
		}
		local Map[Int, ProcessTreeRow] is built: Map();
		local Int is k: order:length() - 1;
		while { k >= 0 } {
			local Int is pid: order:get(index: k, default: 0);
			local ProcessInfo is p: byPid:get(key: pid, default: ProcessInfo());
			local String is key: pid as String;
			local [ProcessTreeRow] is childRows: [];
			if { childrenByPpid:has(key: pid) } then {
				local Array of Int is kids: childrenByPpid:get(key: pid, default: Array());
				times kids:length() { (Int is j)
					local Int is chPid: kids:get(index: j, default: 0);
					if { built:has(key: chPid) } then {
						childRows:push(item: built:get(key: chPid, default: ProcessTreeRow()));
					}
				}
			}
			local Int is desc: descByPid:get(key: pid, default: 0);
			local Boolean is canOpen: inspectableByPid:get(key: key, default: true);
			local ProcessTreeRow is row: (
				id: key,
				label: p:name,
				columns: [p:user, p:group, key],
				expandable: childRows:length() > 0,
				expanded: !collapsedIds:has(key: key),
				canActivate: canOpen,
				badgeText: if { desc > 0 } then { "{{desc}}" } else { '' },
				badgeClickable: desc > 0 && canOpen,
				children: childRows
			);
			built:set(key: pid, value: row);
			k: k - 1;
		}
		local [ProcessTreeRow] is roots: [];
		times rootPids:length() { (Int is i)
			local Int is rp: rootPids:get(index: i, default: 0);
			if { built:has(key: rp) } then {
				roots:push(item: built:get(key: rp, default: ProcessTreeRow()));
			}
		}
		return roots;
	}
}
