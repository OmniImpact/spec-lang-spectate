#! Package specLangSpectate:view
#! Declarative confirmation [Toast] overlay for destructive/target process actions.

## Builds the bottom-aligned confirmation overlay bound to [IProcessCoordinator].
Class is ProcessConfirmOverlay{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'scrap', Button],
		['base', 'signal', SignalBag],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Column, Node, Padding]],
		['base', 'wardrobe', Toast],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessCoordinator]
	];

	## Returns a bottom-aligned [Toast] overlay bound reactively to [proc].
	held Function of Node is build(IProcessCoordinator is proc, SignalBag is bag, String is slotPrefix){
		local Button is confirmBtn: (
			label: proc:confirmActionLabel():current(),
			onClick: local Function(){
				proc:confirmPendingAction();
			}
		);
		bag:track(slot: "{{slotPrefix}}Btn", emitter: proc:confirmActionLabel(), collector: proc:confirmActionLabel():collect(
			onEmit: local Function(String is lbl){
				confirmBtn:label: lbl;
				confirmBtn:invalidate();
			}
		));
		local Button is cancelBtn: (
			label: 'Cancel',
			onClick: local Function(){
				proc:cancelPendingAction();
			}
		);
		local Toast is toast: (
			visible: proc:confirmVisible(),
			titleEmitter: proc:confirmTitle(),
			messageEmitter: proc:confirmMessage(),
			kindEmitter: proc:confirmKind(),
			showCloseButton: true,
			actions: Array([confirmBtn as Node, cancelBtn as Node]),
			onDismiss: local Function(){
				proc:cancelPendingAction();
			}
		);
		return Column(
			visible: proc:confirmVisible(),
			flexFlags: Array([true, false]),
			children: Array([
				Node(),
				Padding(left: 8.0, right: 8.0, bottom: 8.0, child: toast) as Node
			])
		);
	}
}
