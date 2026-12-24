#! Package specLangSpectate:coordinator:interfaces
#! Outbound port for sampling system memory counters.

## Abstraction over OS memory counters for [ActivityCoordinator].
Interface is IMemoryProvider{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'sys', MemoryStats]
	];

	## Returns the latest system memory counters snapshot.
	Function of MemoryStats is sample();
}
