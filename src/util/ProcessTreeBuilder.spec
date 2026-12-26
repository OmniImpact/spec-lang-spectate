#! Package specLangSpectate:util
#! Converts a flat snapshot of [ProcessInfo] entries into a parent/child [TreeNode] forest.

## Builds an expandable [TreeNode] hierarchy from [ProcessInfo] parent/child IDs.
Class is ProcessTreeBuilder{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'struct', [Array, Map]],
		['base', 'sys', ProcessInfo],
		['base', 'wardrobe', TreeNode]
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

	## Returns a map of PID string → total descendant count for [roots].
	held Function of Map[String, Int] is descendantCounts(Array of TreeNode is roots){
		local Array of TreeNode is order: Array();
		local Array of TreeNode is stack: Array();
		local Map[String, Boolean] is visited: Map();
		times roots:length() { (Int is i)
			local TreeNode is rn: roots:get(index: i);
			if { !visited:has(key: rn:id) } then {
				visited:set(key: rn:id, value: true);
				stack:add(item: rn);
			}
		}
		while { stack:length() > 0 } {
			local Int is topIdx: stack:length() - 1;
			local TreeNode is cur: stack:get(index: topIdx);
			stack:removeAt(index: topIdx);
			order:add(item: cur);
			times cur:children:length() { (Int is j)
				local TreeNode is cn: cur:children:get(index: j);
				if { !visited:has(key: cn:id) } then {
					visited:set(key: cn:id, value: true);
					stack:add(item: cn);
				}
			}
		}
		local Map[String, Int] is descById: Map();
		local Int is k: order:length() - 1;
		while { k >= 0 } {
			local TreeNode is node: order:get(index: k);
			local Int is total: 0;
			times node:children:length() { (Int is j)
				local TreeNode is ch: node:children:get(index: j);
				total: total + 1 + descById:get(key: ch:id, default: 0);
			}
			descById:set(key: node:id, value: total);
			if { total > 0 } then {
				node:badgeText: "{{total}}";
				node:badgeClickable: node:canActivate;
			}
			k: k - 1;
		}
		return descById;
	}

	## Builds root [TreeNode]s displaying each process's name, user, group, PID, and numeric descendant badge.
	##
	## Nodes whose ID maps to `true` in [collapsedIds] start collapsed.
	##
	## @param procs: Flat list of running processes.
	## @param collapsedIds: Set of PID keys that the user has collapsed.
	## @param inspectableByPid: Optional map restricting single-PID mini-monitor activation.
	## @return: Root [TreeNode]s with nested parent/child links and descendant badges populated.
	held Function of Array of TreeNode is build(
		Array of ProcessInfo is procs,
		Map[String, Boolean] is collapsedIds: Map(),
		Map[String, Boolean] is inspectableByPid: Map()
	){
		local Map[String, TreeNode] is byPid: Map();
		local Array of TreeNode is nodes: Array();
		procs:each(action: local Function(ProcessInfo is p){
			local String is key: p:pid as String;
			local Array of String is cols: Array([p:user, p:group, key]);
			local Boolean is isCollapsed: collapsedIds:has(key: key);
			local Boolean is canOpen: inspectableByPid:get(key: key, default: true);
			local TreeNode is node: (id: key, label: p:name, expanded: !isCollapsed, canActivate: canOpen, columns: cols);
			byPid:set(key: key, value: node);
			nodes:add(item: node);
		});
		local Array of TreeNode is roots: Array();
		times procs:length() { (Int is i)
			local ProcessInfo is p: procs:get(index: i);
			local TreeNode is node: nodes:get(index: i);
			local String is pKey: p:ppid as String;
			if { p:ppid > 0 && p:ppid != p:pid && byPid:has(key: pKey) } then {
				local TreeNode is parent: byPid:get(key: pKey, default: node);
				parent:children:add(item: node);
				parent:expandable: true;
			} else {
				roots:add(item: node);
			}
		}
		ProcessTreeBuilder:descendantCounts(roots: roots);
		return roots;
	}
}
