#! Package specLangSpectate:util
#! Production hardware metadata adapter implementing [IHardwareInfoProvider].

## Reads static host hardware and platform metadata via `base:sys:SystemStats`.
Class of IHardwareInfoProvider is SystemHardwareProvider{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'sys', [HardwareInfo, SystemStats]],
		['specLangSpectate', 'coordinator', 'interfaces', IHardwareInfoProvider]
	];

	local HardwareInfo is cached: ();
	local Boolean is loaded: false;

	## Returns cached static host [HardwareInfo].
	replace Function of HardwareInfo is hardwareInfo(){
		if { !loaded } then {
			cached: SystemStats():hardwareInfo();
			loaded: true;
		}
		return cached;
	}
}
