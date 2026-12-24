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

	replace Function of Boolean is supportsIo(){
		Disk():supportsIo()
	}

	replace Function of Array of DiskPartition is listPartitions(){
		Disk():listPartitions()
	}

	replace Function of Array of DiskIoStats is listDiskIo(){
		Disk():listDiskIo()
	}
}
