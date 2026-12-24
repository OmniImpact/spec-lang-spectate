#! Package specLangSpectate:coordinator:interfaces
#! Outbound port for querying mounted storage partitions and block-device I/O.

## Narrow port returning storage capacity and I/O counters.
Interface is IDiskProvider{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [DiskIoStats, DiskPartition]]
	];

	## Returns `true` if block-device I/O counters are supported on this OS.
	Function of Boolean is supportsIo();

	## Returns mounted non-pseudo storage partitions.
	Function of Array of DiskPartition is listPartitions();

	## Returns cumulative I/O counters for active block devices.
	Function of Array of DiskIoStats is listDiskIo();
}
