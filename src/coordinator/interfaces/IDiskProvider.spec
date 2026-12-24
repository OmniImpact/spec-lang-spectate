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
	##
	## @return: `true` when I/O counters are available.
	Function of Boolean is supportsIo();

	## Returns mounted non-pseudo storage partitions.
	##
	## @return: List of [DiskPartition] snapshots.
	Function of Array of DiskPartition is listPartitions();

	## Returns cumulative I/O counters for active block devices.
	##
	## @return: List of [DiskIoStats] snapshots.
	Function of Array of DiskIoStats is listDiskIo();
}
