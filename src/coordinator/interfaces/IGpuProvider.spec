#! Package specLangSpectate:coordinator:interfaces
#! Outbound port for sampling GPU utilization and VRAM counters.

## Narrow port returning host GPU utilization and VRAM counters.
Interface is IGpuProvider{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'sys', GpuStats]
	];

	## Returns the latest GPU counters snapshot.
	##
	## @return: Latest [GpuStats] sample (`present == false` when no GPU is detected).
	Function of GpuStats is sample();
}
