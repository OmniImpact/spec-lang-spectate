#! Package specLangSpectate:view
#! Shared global tooltip overlay wrapper for root window views.

## Wraps a root widget tree in a reactive `base:stitch:Tooltip` overlay.
Class is ViewChrome{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'stitch', Tooltip],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Node, ZStack]]
	];

	## Attaches a global [Tooltip] overlay targeting [root] and returns the stacked [Node].
	##
	## @param root: Window root content node.
	## @return: [ZStack] containing [root] and its [Tooltip] overlay.
	held Function of Node is withTooltips(Node is root){
		local Tooltip is tips: ();
		tips:setTarget(root: root);
		return ZStack(children: Array([root, tips as Node]));
	}
}
