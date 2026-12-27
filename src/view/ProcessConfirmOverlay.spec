#! Package specLangSpectate:view
#! Pure declarative confirmation [Toast] overlay for destructive/target process actions.

## Builds the bottom-aligned confirmation overlay bound to [IProcessCoordinator] and [ProcessUiAdapter].
Class is ProcessConfirmOverlay{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'stitch', Button],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Column, Node, Padding]],
		['base', 'wardrobe', Toast],
		['specLangSpectate', 'adapter', ProcessUiAdapter],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessCoordinator],
		['specLangSpectate', 'util', MonitorLabels]
	];

	## Returns a bottom-aligned [Toast] overlay bound reactively to [proc] and [procUi].
	##
	## @param proc: Process coordination contract supplying toast text emitters and confirm/cancel intents.
	## @param procUi: View adapter supplying mapped `ToastKind` emitter.
	## @return: Overlay [Node] bound to `proc:confirmVisible`.
	held Function of Node is build(IProcessCoordinator is proc, ProcessUiAdapter is procUi){
		local Button is confirmBtn: (
			label: proc:confirmActionLabel,
			onClick: proc:confirmPendingAction
		);
		local Button is cancelBtn: (
			label: MonitorLabels:CANCEL,
			onClick: proc:cancelPendingAction
		);
		local Toast is toast: (
			titleEmitter: proc:confirmTitle,
			messageEmitter: proc:confirmMessage,
			kindEmitter: procUi:confirmKind,
			showCloseButton: true,
			actions: Array([confirmBtn as Node, cancelBtn as Node]),
			onDismiss: proc:cancelPendingAction
		);
		return Column(
			visible: proc:confirmVisible,
			flexFlags: Array([true, false]),
			children: Array([
				Node(),
				Padding(left: 8.0, right: 8.0, bottom: 8.0, child: toast) as Node
			])
		);
	}
}
