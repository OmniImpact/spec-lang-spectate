#! Package specLangSpectate:coordinator
#! Shared process-action capability and icon resolver injected into process coordinators.

## Eliminates duplicated `can*()` and `*Icon()` boilerplate across [ProcessCoordinator] and [MiniMonitorCoordinator].
Class is ProcessActionCapabilities{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'sys', ProcessAction],
		['specLangSpectate', 'coordinator', 'interfaces', [IIconProvider, IProcessProvider]]
	];

	local IProcessProvider is provider;
	local IIconProvider is icons;

	## Initializes [ProcessActionCapabilities] with [provider] and [icons].
	replace Function is init(IProcessProvider is provider, IIconProvider is icons){
		:provider: provider;
		:icons: icons;
	}

	## Whether pausing processes is supported.
	Function of Boolean is canPause(){ provider:supportsAction(action: ProcessAction:PAUSE) }
	## Whether resuming processes is supported.
	Function of Boolean is canResume(){ provider:supportsAction(action: ProcessAction:RESUME) }
	## Whether interrupting processes is supported.
	Function of Boolean is canInterrupt(){ provider:supportsAction(action: ProcessAction:INTERRUPT) }
	## Whether reloading processes (SIGHUP) is supported.
	Function of Boolean is canReload(){ provider:supportsAction(action: ProcessAction:HANGUP) }
	## Whether graceful termination is supported.
	Function of Boolean is canTerminate(){ provider:supportsAction(action: ProcessAction:TERMINATE) }
	## Whether force-kill is supported.
	Function of Boolean is canKill(){ provider:supportsAction(action: ProcessAction:KILL) }

	## SVG markup for Pause.
	Function of String is pauseIcon(){ icons:forProcessAction(action: ProcessAction:PAUSE) }
	## SVG markup for Resume.
	Function of String is resumeIcon(){ icons:forProcessAction(action: ProcessAction:RESUME) }
	## SVG markup for Interrupt.
	Function of String is interruptIcon(){ icons:forProcessAction(action: ProcessAction:INTERRUPT) }
	## SVG markup for Reload.
	Function of String is reloadIcon(){ icons:forProcessAction(action: ProcessAction:HANGUP) }
	## SVG markup for Terminate.
	Function of String is terminateIcon(){ icons:forProcessAction(action: ProcessAction:TERMINATE) }
	## SVG markup for Kill.
	Function of String is killIcon(){ icons:forProcessAction(action: ProcessAction:KILL) }
}
