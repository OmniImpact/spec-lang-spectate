#! Package specLangSpectate:view
#! Shared anchored Popover control for chart history time-window selection.

## Builds the time-window footer button wrapped in `base:wardrobe:Popover`.
Class is WindowControlChrome{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, TextEmitter]],
		['base', 'stitch', [Button, Clickable, Label, TextInput]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Align, Node, Row]],
		['base', 'wardrobe', Popover],
		['specLangSpectate', 'util', MonitorLabels]
	];

	## Returns a footer button anchored to a `base:wardrobe:Popover` for editing the window duration.
	held Function of Node is build(
		TextEmitter is label,
		TextEmitter is input,
		BoolEmitter is open,
		Function is onToggle,
		Function is onChange,
		Function is onSubmit,
		Function is onApply
	){
		local Node is anchorBtn: Clickable(
			compact: true,
			tooltip: MonitorLabels:TIP_WINDOW_BTN,
			onClick: onToggle,
			child: Label(text: label) as Node
		);
		local Node is popInput: TextInput(
			text: input,
			placeholder: MonitorLabels:WINDOW_PLACEHOLDER,
			minWidthPt: 48.0,
			maxWidthPt: 60.0,
			heightPt: 18.0,
			tooltip: MonitorLabels:TIP_WINDOW_INPUT,
			onChange: onChange,
			onSubmit: onSubmit
		);
		local Node is popApply: Button(
			label: MonitorLabels:SET,
			onClick: onApply
		);
		local Node is content: Row(
			gapPt: 4.0,
			crossAlign: Align:CENTER,
			children: Array([
				popInput,
				Label(text: MonitorLabels:UNIT_SEC_SHORT) as Node,
				popApply
			])
		);
		return Popover(
			anchor: anchorBtn,
			content: content,
			open: open,
			toggleOnAnchorClick: false,
			closeOnOutsideClick: true,
			closeOnEscape: true,
			scrollable: false,
			draggable: false,
			showCloseButton: false,
			padPt: 4.0,
			minWidthPt: 96.0,
			minHeightPt: 24.0
		);
	}
}
