#! Package specLangSpectate:util
#! Live [IMemoryProvider] adapter backed by `base:sys:SystemStats`.

## Implements [IMemoryProvider] using [SystemStats:memory].
Class of IMemoryProvider is SystemMemoryProvider{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'sys', [MemoryStats, SystemStats]],
		['specLangSpectate', 'coordinator', 'interfaces', IMemoryProvider]
	];

	local SystemStats is stats: ();

	## Returns the latest system memory counters snapshot.
	replace Function of MemoryStats is sample(){
		return stats:memory();
	}
}
