#! Package specLangSpectate:coordinator:interfaces
#! Narrow contract exposing OS-supported process control actions and their icons.

## Shared capability flags and SVG icon accessors for process-control bars.
Interface is IProcessActionCapabilities{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	## Returns `true` if pausing processes is supported.
	Function of Boolean is canPause();
	## Returns `true` if resuming processes is supported.
	Function of Boolean is canResume();
	## Returns `true` if interrupting processes is supported.
	Function of Boolean is canInterrupt();
	## Returns `true` if reloading processes (SIGHUP) is supported.
	Function of Boolean is canReload();
	## Returns `true` if graceful termination is supported.
	Function of Boolean is canTerminate();
	## Returns `true` if force-kill is supported.
	Function of Boolean is canKill();

	## Returns the SVG markup for Pause.
	Function of String is pauseIcon();
	## Returns the SVG markup for Resume.
	Function of String is resumeIcon();
	## Returns the SVG markup for Interrupt.
	Function of String is interruptIcon();
	## Returns the SVG markup for Reload.
	Function of String is reloadIcon();
	## Returns the SVG markup for Terminate.
	Function of String is terminateIcon();
	## Returns the SVG markup for Kill.
	Function of String is killIcon();
}
