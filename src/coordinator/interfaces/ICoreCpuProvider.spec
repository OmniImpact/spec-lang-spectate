#! Package specLangSpectate:coordinator:interfaces
#! Outbound port for sampling cumulative per-core CPU tick counters.

## Narrow port returning per-core CPU snapshots for Activity Monitor.
Interface is ICoreCpuProvider{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['specLangSpectate', 'model', CoreCpuSnapshot]
	];

	## Returns cumulative per-core `(total, idle)` tick counters.
	Function of CoreCpuSnapshot is sample();
}
