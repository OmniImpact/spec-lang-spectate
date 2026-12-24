#! Package specLangSpectate:util
#! Live [IDiskProvider] adapter backed by `base:sys:Disk`.

## Queries mounted partitions and block-device I/O via `base:sys:Disk`.
Class of IDiskProvider is SystemDiskProvider{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [Disk, DiskIoStats, DiskPartition]],
		['specLangSpectate', 'coordinator', 'interfaces', IDiskProvider]
	];

	local Disk is disk: ();

	## Returns `true` when block-device I/O counters are available on this OS.
	##
	## @return: `true` if disk I/O counters are supported.
	replace Function of Boolean is supportsIo(){
		return disk:supportsIo();
	}

	## Returns mounted filesystem partitions with capacity and usage metrics.
	##
	## @return: List of mounted [DiskPartition] snapshots.
	replace Function of Array of DiskPartition is listPartitions(){
		return disk:listPartitions();
	}

	## Returns cumulative block-device I/O counters.
	##
	## @return: List of [DiskIoStats] snapshots.
	replace Function of Array of DiskIoStats is listDiskIo(){
		return disk:listDiskIo();
	}
}
