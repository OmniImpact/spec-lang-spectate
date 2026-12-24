#! Package specLangSpectate:coordinator:interfaces
#! Outbound port for sampling GPU utilization and VRAM counters.

## Abstraction over OS GPU counters for [ActivityCoordinator].
Interface is IGpuProvider{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'sys', GpuStats]
	];

	## Returns the latest GPU counters snapshot.
	Function of GpuStats is sample();
}
