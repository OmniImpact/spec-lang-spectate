#! Package specLangSpectate:util
#! Preloaded SVG icon catalog implementing [IIconProvider].

## Loads bundled SVG assets once and serves them to coordinators without ambient I/O.
Class of IIconProvider is IconCatalog{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'struct', Map],
		['base', 'sys', ProcessAction],
		['specLangSpectate', 'coordinator', 'interfaces', IIconProvider],
		['specLangSpectate', 'util', MonitorIcons]
	];

	local Map[String, String] is cache: Map();

	## Initializes [IconCatalog], optionally preloading all known icon paths.
	replace Function is init(Boolean is preload: true){
		if { !preload } then { return; }
		local [String] is paths: [
			MonitorIcons:APP_ICON, MonitorIcons:SUN, MonitorIcons:MOON, MonitorIcons:ABOUT,
			MonitorIcons:REFRESH_CLOCK, MonitorIcons:PAUSE, MonitorIcons:RESUME, MonitorIcons:STOP,
			MonitorIcons:KILL, MonitorIcons:INTERRUPT, MonitorIcons:RELOAD, MonitorIcons:CORE_BARS,
			MonitorIcons:FLAME, MonitorIcons:SWAP, MonitorIcons:PIN, MonitorIcons:OPACITY
		];
		times paths:length() { (Int is i)
			local String is p: paths:get(index: i, default: '');
			cache:set(key: p, value: MonitorIcons:load(path: p));
		}
	}

	## Returns the cached SVG markup for [path], or `''` if missing.
	replace Function of String is icon(String is path){
		return cache:get(key: path, default: '');
	}

	## Returns the cached SVG markup for process control [action].
	replace Function of String is forProcessAction(ProcessAction is action){
		local String is path: match(on: action, when: [
			ProcessAction:PAUSE:     { MonitorIcons:PAUSE },
			ProcessAction:RESUME:    { MonitorIcons:RESUME },
			ProcessAction:TERMINATE: { MonitorIcons:STOP },
			ProcessAction:INTERRUPT: { MonitorIcons:INTERRUPT },
			ProcessAction:HANGUP:    { MonitorIcons:RELOAD },
			ProcessAction:KILL:      { MonitorIcons:KILL }
		]);
		return cache:get(key: path, default: '');
	}
}
