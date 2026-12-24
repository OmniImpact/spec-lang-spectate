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

	## Builds root [TreeNode]s displaying each process's name, user, group, and PID.
	##
	## Nodes whose ID maps to `true` in [collapsedIds] start collapsed.
	##
	## @param procs: Flat list of running processes.
	## @param collapsedIds: Set of PID keys that the user has collapsed.
	## @return: Root [TreeNode]s with nested parent/child links populated.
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
		return roots;
	}
}
