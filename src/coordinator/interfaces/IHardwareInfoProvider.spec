#! Package specLangSpectate:coordinator:interfaces
#! Outbound port providing static host hardware and platform metadata.

## Supplies host [HardwareInfo] to coordinators without coupling to `SystemStats`.
Interface is IHardwareInfoProvider{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'sys', HardwareInfo]
	];

	## Returns static host hardware and OS metadata.
	Function of HardwareInfo is hardwareInfo();
}
