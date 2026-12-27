#! Package specLangSpectate:util
#! Display labels and ordering for [ProcessAction] controls.

## Shared metadata mapping [ProcessAction] values to UI labels and order.
Class is ProcessActionMeta{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'sys', ProcessAction],
		['specLangSpectate', 'util', MonitorLabels]
	];

	## Returns the canonical display order for process-control actions.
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
	held Function of String is label(ProcessAction is action){
		return match(on: action, when: [
			ProcessAction:PAUSE:     { MonitorLabels:PAUSE },
			ProcessAction:RESUME:    { MonitorLabels:RESUME },
			ProcessAction:TERMINATE: { MonitorLabels:TERMINATE },
			ProcessAction:INTERRUPT: { MonitorLabels:INTERRUPT },
			ProcessAction:HANGUP:    { MonitorLabels:RELOAD },
			ProcessAction:KILL:      { MonitorLabels:KILL }
		]);
	}
}
