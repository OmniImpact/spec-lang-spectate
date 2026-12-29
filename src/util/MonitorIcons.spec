#! Package specLangSpectate:util
#! Loader for bundled SVG icon assets.

## Resolves SVG icons from the executable bundle with a local-file fallback.
Class is MonitorIcons{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'sys', [Bundle, File, ProcessAction]]
	];

	## Bundled path for the application window icon.
	held String is APP_ICON: 'resources/icons/app-icon.svg';
	## Bundled path for the light-theme sun icon.
	held String is SUN: 'resources/icons/sun.svg';
	## Bundled path for the dark-theme moon icon.
	held String is MOON: 'resources/icons/moon.svg';
	## Bundled path for the About button icon.
	held String is ABOUT: 'resources/icons/about.svg';
	## Bundled path for the refresh-rate clock icon.
	held String is REFRESH_CLOCK: 'resources/icons/refresh-clock.svg';
	## Bundled path for the process Pause action icon.
	held String is PAUSE: 'resources/icons/pause.svg';
	## Bundled path for the process Resume action icon.
	held String is RESUME: 'resources/icons/resume.svg';
	## Bundled path for the process Terminate action icon.
	held String is STOP: 'resources/icons/stop.svg';
	## Bundled path for the process Kill action icon.
	held String is KILL: 'resources/icons/kill.svg';
	## Bundled path for the process Interrupt action icon.
	held String is INTERRUPT: 'resources/icons/interrupt.svg';
	## Bundled path for the process Reload action icon.
	held String is RELOAD: 'resources/icons/reload.svg';
	## Bundled path for the Activity Monitor per-core bars toggle icon.
	held String is CORE_BARS: 'resources/icons/core-bars.svg';
	## Bundled path for the Activity Monitor CPU temperature gauge toggle icon.
	held String is FLAME: 'resources/icons/flame.svg';
	## Bundled path for the Activity Monitor Swap gauge toggle icon.
	held String is SWAP: 'resources/icons/swap.svg';
	## Bundled path for the mini-monitor window pin toggle icon.
	held String is PIN: 'resources/icons/pin.svg';
	## Bundled path for the mini-monitor window opacity lens icon.
	held String is OPACITY: 'resources/icons/opacity.svg';
	local held Bundle is bundle: ();

	## Returns the bundled resource path for process [action].
	##
	## @param action: Process control action to resolve an icon path for.
	## @return: Relative SVG resource path.
	held Function of String is pathForProcessAction(ProcessAction is action){
		return match(on: action, when: [
			ProcessAction:PAUSE:     { MonitorIcons:PAUSE },
			ProcessAction:RESUME:    { MonitorIcons:RESUME },
			ProcessAction:TERMINATE: { MonitorIcons:STOP },
			ProcessAction:INTERRUPT: { MonitorIcons:INTERRUPT },
			ProcessAction:HANGUP:    { MonitorIcons:RELOAD },
			ProcessAction:KILL:      { MonitorIcons:KILL }
		]);
	}

	## Returns the SVG source for process [action].
	##
	## @param action: Process control action to resolve an icon for.
	## @return: Raw SVG markup string, or empty string if missing.
	held Function of String is forProcessAction(ProcessAction is action){
		return MonitorIcons:load(path: MonitorIcons:pathForProcessAction(action: action));
	}

	## Loads SVG source at [path] from the bundle, falling back to the filesystem.
	##
	## @param path: Relative resource path to the SVG file.
	## @return: Raw SVG markup string, or empty string if unavailable.
	held Function of String is load(String is path){
		local String is bundled: MonitorIcons:bundle:readText(path: path, default: '');
		if { bundled:length() > 0 } then { return bundled; }
		return File():fileRead(path: path, default: '');
	}
}
