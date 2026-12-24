#! Package specLangSpectate:coordinator:interfaces
#! Outbound port for sampling system memory counters.

## Narrow port returning host RAM usage counters.
Interface is IMemoryProvider{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'sys', MemoryStats]
	];

	## Returns the latest system memory counters snapshot.
	##
	## @return: Latest [MemoryStats] sample (used, buffers, cached, total).
	Function of MemoryStats is sample();
}
