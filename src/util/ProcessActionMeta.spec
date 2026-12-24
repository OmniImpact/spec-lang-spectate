#! Package specLangSpectate:util
#! Display labels and ordering for [ProcessAction] controls.

## Shared metadata mapping [ProcessAction] values to UI labels and order.
Class is ProcessActionMeta{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'sys', ProcessAction]
	];

	## Returns the canonical display order for process-control actions.
	##
	## @return: Ordered list of [ProcessAction] values.
	held Function of [ProcessAction] is ordered(){
		return [
			ProcessAction:PAUSE,
			ProcessAction:RESUME,
			ProcessAction:TERMINATE,
			ProcessAction:INTERRUPT,
			ProcessAction:HANGUP,
			ProcessAction:KILL
		];
	}

	## Returns the concise button label for [action].
	##
	## @param action: Process control action.
	## @return: Human-readable action label.
	held Function of String is label(ProcessAction is action){
		return match(on: action, when: [
			ProcessAction:PAUSE:     { 'Pause' },
			ProcessAction:RESUME:    { 'Resume' },
			ProcessAction:TERMINATE: { 'Stop' },
			ProcessAction:INTERRUPT: { 'Interrupt' },
			ProcessAction:HANGUP:    { 'Reload' },
			ProcessAction:KILL:      { 'Kill' }
		]);
	}
}
