#! Package specLangSpectate:view
#! Shared global tooltip overlay wrapper for root window views.

## Wraps a root widget tree in a reactive `base:stitch:Tooltip` overlay.
Class is ViewChrome{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'signal', TextEmitter],
		['base', 'stitch', [Label, Tooltip]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Align, Node, Row, ZStack]]
	];

	## Builds a compact bold muted key label beside a reactive value emitter.
	held Function of Node is infoPair(String is keyLabel, TextEmitter is valEmitter, Float is sizeMultiplier: 1.0){
		return Row(
			gapPt: 6.0,
			crossAlign: Align:CENTER,
			children: Array([
				Label(text: keyLabel, bold: true, muted: true, sizeMultiplier: sizeMultiplier) as Node,
				Label(text: valEmitter, sizeMultiplier: sizeMultiplier) as Node
			])
		);
	}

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
