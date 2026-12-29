#! Package specLangSpectate:view
#! Shared pin/opacity buttons and slider popover chrome for mini-monitor secondary windows.

## Builds reusable declarative pin/opacity controls and popover overlay for mini-monitor views.
Class is MiniMonitorChrome{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, FloatEmitter]],
		['base', 'stitch', [Panel, Slider]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Column, Node, Padding, Row]],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', IconButton]
	];

	## Returns the compact opacity icon button.
	held Function of Node is opacityButton(String is svg, Function() is onClick){
		return IconButton:makeIconOnly(svg: svg, tooltip: MonitorLabels:TIP_OPACITY, onClick: onClick);
	}

	## Returns the compact pin icon button.
	held Function of Node is pinButton(String is svg, Function() is onClick){
		return IconButton:makeIconOnly(svg: svg, tooltip: MonitorLabels:TIP_PIN, onClick: onClick);
	}

	## Returns a right-aligned opacity slider popover anchored at [topOffsetPt].
	held Function of Node is opacityPopoverRow(
		BoolEmitter is open,
		FloatEmitter is value,
		Function(Float) is onChange,
		Float is topOffsetPt: 2.0
	){
		local Node is card: Panel(
			visible: open,
			paddingPt: 6.0,
			child: Slider(
				minVal: 20.0,
				maxVal: 100.0,
				value: value,
				step: 1.0,
				widthPt: 110.0,
				tooltip: MonitorLabels:TIP_OPACITY_SLIDER,
				onChange: onChange
			) as Node
		);
		return Row(
			flexFlags: Array([true, false]),
			children: Array([
				Node(),
				Padding(right: 6.0, top: topOffsetPt, child: card) as Node
			])
		);
	}

	## Wraps an opacity popover row at the top-right of an overlay stack.
	held Function of Node is opacityOverlay(
		BoolEmitter is open,
		FloatEmitter is value,
		Function(Float) is onChange,
		Float is topOffsetPt: 24.0
	){
		return Column(
			flexFlags: Array([false, true]),
			children: Array([
				MiniMonitorChrome:opacityPopoverRow(open: open, value: value, onChange: onChange, topOffsetPt: topOffsetPt),
				Node()
			])
		);
	}
}
