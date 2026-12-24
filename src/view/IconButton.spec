#! Package specLangSpectate:view
#! Reusable compact icon+label clickable button helper.

## Builds compact tintable icon+label buttons using [Clickable].
Class is IconButton{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, TextEmitter]],
		['base', 'stitch', [Clickable, ImageSvg, Label]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Align, Node, Row]]
	];

	## Returns a compact clickable button with [svg], [label], [tooltip], [visible], and [onClick].
	##
	## @param svg: Static SVG markup or reactive [TextEmitter] for the leading icon.
	## @param label: Static label text or reactive [TextEmitter].
	## @param tooltip: Hover tooltip string.
	## @param onClick: Click callback (typically a Coordinator method reference).
	## @param visible: Static visibility flag or reactive [BoolEmitter] (defaults to `true`).
	## @return: Configured [Node] for placement in a toolbar or bar.
	held Function of Node is make(
		String | TextEmitter is svg,
		String | TextEmitter is label,
		String is tooltip,
		Function() is onClick,
		Boolean | BoolEmitter is visible: true
	){
		return Clickable(
			compact: true,
			tooltip: tooltip,
			visible: visible,
			onClick: onClick,
			child: Row(
				gapPt: 4.0,
				crossAlign: Align:CENTER,
				children: Array([
					ImageSvg(svg: svg, widthPt: 11.0, heightPt: 11.0, useTint: true) as Node,
					Label(text: label) as Node
				])
			)
		);
	}
}
