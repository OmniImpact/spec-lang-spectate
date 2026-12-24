#! Package specLangSpectate:util
#! Loader for bundled SVG icon assets.

## Resolves SVG icons from the executable bundle with a local-file fallback.
Class is MonitorIcons{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'sys', [Bundle, File, ProcessAction]]
	];

	held String is APP_ICON: 'resources/icons/app-icon.svg';
	held String is SUN: 'resources/icons/sun.svg';
	held String is MOON: 'resources/icons/moon.svg';
	held String is ABOUT: 'resources/icons/about.svg';
	held String is REFRESH_CLOCK: 'resources/icons/refresh-clock.svg';
	held String is PAUSE: 'resources/icons/pause.svg';
	held String is RESUME: 'resources/icons/resume.svg';
	held String is STOP: 'resources/icons/stop.svg';
	held String is KILL: 'resources/icons/kill.svg';
	held String is INTERRUPT: 'resources/icons/interrupt.svg';
	held String is RELOAD: 'resources/icons/reload.svg';
	held String is CORE_BARS: 'resources/icons/core-bars.svg';
	held String is FLAME: 'resources/icons/flame.svg';
	held Bundle is bundle: ();

	## Returns the SVG source for process [action].
	held Function of String is forProcessAction(ProcessAction is action){
		local String is path: match(on: action, when: [
			ProcessAction:PAUSE:     { MonitorIcons:PAUSE },
			ProcessAction:RESUME:    { MonitorIcons:RESUME },
			ProcessAction:TERMINATE: { MonitorIcons:STOP },
			ProcessAction:INTERRUPT: { MonitorIcons:INTERRUPT },
			ProcessAction:HANGUP:    { MonitorIcons:RELOAD },
			ProcessAction:KILL:      { MonitorIcons:KILL }
		]);
		return MonitorIcons:load(path: path);
	}

	## Loads SVG source at [path] from the bundle, falling back to the filesystem.
	held Function of String is load(String is path){
		local String is bundled: MonitorIcons:bundle:readText(path: path, default: '');
		if { bundled:length() > 0 } then { return bundled; }
		return File():fileRead(path: path, default: '');
	}
}
