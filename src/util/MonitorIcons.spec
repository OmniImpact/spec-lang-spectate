#! Package specLangSpectate:util
#! Loader for bundled SVG icon assets.

## Resolves SVG icons from the executable bundle with a local-file fallback.
Class is MonitorIcons{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'sys', [Bundle, File]]
	];

	held String is APP_ICON: 'resources/icons/app-icon.svg';
	held String is SUN: 'resources/icons/sun.svg';
	held String is MOON: 'resources/icons/moon.svg';
	held String is ABOUT: 'resources/icons/about.svg';
	held Bundle is bundle: ();

	## Loads SVG source at [path] from the bundle, falling back to the filesystem.
	held Function of String is load(String is path){
		local String is bundled: MonitorIcons:bundle:readText(path: path, default: '');
		if { bundled:length() > 0 } then { return bundled; }
		return File():fileRead(path: path, default: '');
	}
}
