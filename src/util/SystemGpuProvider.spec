#! Package specLangSpectate:util
#! Live [IGpuProvider] adapter backed by `base:sys:SystemStats`.

## Implements [IGpuProvider] using [SystemStats:gpu].
Class of IGpuProvider is SystemGpuProvider{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'sys', [GpuStats, SystemStats]],
		['specLangSpectate', 'coordinator', 'interfaces', IGpuProvider]
	];

	local SystemStats is stats: ();

	replace Function of GpuStats is sample(){
		return stats:gpu();
	}
}
