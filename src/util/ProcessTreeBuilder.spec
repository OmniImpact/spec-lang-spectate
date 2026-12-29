#! Package specLangSpectate:util
#! Converts a flat snapshot of [ProcessInfo] entries into an immutable [ProcessTreeRow] forest.

## Builds a pure expandable [ProcessTreeRow] hierarchy from [ProcessInfo] parent/child IDs.
Class is ProcessTreeBuilder{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'struct', Array],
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
		local [Int: Array of Int] is childrenByPpid: ();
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
		local [Int: Boolean] is visited: ();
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
		[Int: Array of Int] is childrenByPpid,
		Int is cur,
		[Int: Boolean] is inSet,
		[Int: Boolean] is visited,
		[Int] is stack
	){
		if { !childrenByPpid:has(key: cur) } then { return; }
		local Array of Int is kids: childrenByPpid:get(key: cur, default: Array());
		times kids:length() { (Int is j)
			local Int is ch: kids:get(index: j, default: 0);
			if { inSet:has(key: ch) && !visited:has(key: ch) } then {
				visited:set(key: ch, value: true);
				stack:push(item: ch);
			}
		}
	}

	## Purely computes PID -> total descendant count from [childrenByPpid] and [allPids].
	held Function of [Int: Int] is descendantCounts([Int: Array of Int] is childrenByPpid, [Int] is allPids){
		local [Int] is order: [];
		local [Int] is stack: [];
		local [Int: Boolean] is inSet: ();
		times allPids:length() { (Int is i)
			inSet:set(key: allPids:get(index: i, default: 0), value: true);
		}
		local [Int: Boolean] is visited: ();
		times allPids:length() { (Int is i)
			local Int is pid: allPids:get(index: i, default: 0);
			if { !visited:has(key: pid) } then {
				visited:set(key: pid, value: true);
				stack:push(item: pid);
				while { stack:length() > 0 } {
					local Int is cur: stack:pop();
					order:push(item: cur);
					ProcessTreeBuilder:pushUnvisitedKids(
						childrenByPpid: childrenByPpid, cur: cur, inSet: inSet, visited: visited, stack: stack
					);
				}
			}
		}
		local [Int: Int] is descByPid: ();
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

	## Builds a PPID -> direct-children map for all valid parent links present in [byPid].
	held Function of [Int: Array of Int] is buildChildrenMap(Array of ProcessInfo is procs, [Int: ProcessInfo] is byPid){
		local [Int: Array of Int] is childrenByPpid: ();
		times procs:length() { (Int is i)
			local ProcessInfo is p: procs:get(index: i);
			if { p:ppid > 0 && p:ppid != p:pid && byPid:has(key: p:ppid) } then {
				if { !childrenByPpid:has(key: p:ppid) } then {
					childrenByPpid:set(key: p:ppid, value: Array());
				}
				childrenByPpid:get(key: p:ppid, default: Array()):add(item: p:pid);
			}
		}
		return childrenByPpid;
	}

	## Builds immutable root [ProcessTreeRow]s with parent/child links and descendant badges.
	held Function of [ProcessTreeRow] is build(
		Array of ProcessInfo is procs,
		[String: Boolean] is collapsedIds: (),
		[String: Boolean] is inspectableByPid: ()
	){
		local [Int: ProcessInfo] is byPid: ();
		local [Int] is allPids: [];
		times procs:length() { (Int is i)
			local ProcessInfo is p: procs:get(index: i);
			byPid:set(key: p:pid, value: p);
			allPids:push(item: p:pid);
		}
		local [Int: Array of Int] is childrenByPpid: ProcessTreeBuilder:buildChildrenMap(procs: procs, byPid: byPid);
		local [Int] is rootPids: [];
		times procs:length() { (Int is i)
			local ProcessInfo is p: procs:get(index: i);
			if { !(p:ppid > 0 && p:ppid != p:pid && byPid:has(key: p:ppid)) } then {
				rootPids:push(item: p:pid);
			}
		}
		local [Int: Int] is descByPid: ProcessTreeBuilder:descendantCounts(childrenByPpid: childrenByPpid, allPids: allPids);
		local [Int] is order: [];
		local [Int] is stack: [];
		local [Int: Boolean] is seen: ();
		times rootPids:length() { (Int is i)
			local Int is rp: rootPids:get(index: i, default: 0);
			if { !seen:has(key: rp) } then { seen:set(key: rp, value: true); stack:push(item: rp); }
		}
		while { stack:length() > 0 } {
			local Int is cur: stack:pop();
			order:push(item: cur);
			if { childrenByPpid:has(key: cur) } then {
				local Array of Int is kids: childrenByPpid:get(key: cur, default: Array());
				times kids:length() { (Int is j)
					local Int is ch: kids:get(index: j, default: 0);
					if { !seen:has(key: ch) } then { seen:set(key: ch, value: true); stack:push(item: ch); }
				}
			}
		}
		local [Int: ProcessTreeRow] is built: ();
		local ProcessInfo is emptyProc: ();
		local ProcessTreeRow is emptyRow: ();
		local Int is k: order:length() - 1;
		while { k >= 0 } {
			local Int is pid: order:get(index: k, default: 0);
			local ProcessInfo is p: byPid:get(key: pid, default: emptyProc);
			local String is key: pid as String;
			local [ProcessTreeRow] is childRows: [];
			if { childrenByPpid:has(key: pid) } then {
				local Array of Int is kids: childrenByPpid:get(key: pid, default: Array());
				times kids:length() { (Int is j)
					local Int is chPid: kids:get(index: j, default: 0);
					if { built:has(key: chPid) } then {
						childRows:push(item: built:get(key: chPid, default: emptyRow));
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
				roots:push(item: built:get(key: rp, default: emptyRow));
			}
		}
		return roots;
	}
}
