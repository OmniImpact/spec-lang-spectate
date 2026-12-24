#! Package specLangSpectate:view
#! Reusable compact icon+label clickable button helper.

## Builds compact tintable icon+label buttons using [Clickable].
Class is IconButton{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'signal', TextEmitter],
		['base', 'stitch', [Clickable, ImageSvg, Label]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Align, Node, Row]]
	];

	## Returns a compact clickable button with [svg], [label], [tooltip], and [onClick].
	held Function of Node is make(
		String | TextEmitter is svg,
		String | TextEmitter is label,
		String is tooltip,
		Function() is onClick
	){
		return Clickable(
			compact: true,
			tooltip: tooltip,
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
