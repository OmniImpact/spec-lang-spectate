#! Package specLangSpectate:coordinator:interfaces
#! Narrow capability contract for the Disk Status tab.

## Drives partition GroupBoxes (with matched block-device I/O) and the disk summary footer.
Interface is IDiskCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, ListEmitter, TextEmitter]],
		['specLangSpectate', 'coordinator', 'interfaces', IChartWindowCoordinator],
		['specLangSpectate', 'model', [DiskGroupRow, DiskIoRow, DiskVolumeRow, UnmountedPartitionRow]]
	];

	## Emits physical disk groups containing their mounted partition rows.
	ListEmitter of DiskGroupRow is diskGroups;

	## Emits unmounted partitions with available metadata and I/O rates.
	ListEmitter of UnmountedPartitionRow is unmountedPartitions;

	## Emits `true` when at least one unmounted partition is present.
	BoolEmitter is hasUnmountedPartitions;

	## Emits formatted partition cards with matched I/O metrics.
	ListEmitter of DiskVolumeRow is volumes;

	## Emits I/O cards for block devices that did not match any mounted partition.
	ListEmitter of DiskIoRow is unmatchedIo;

	## Emits `true` when at least one unmatched block device has I/O counters.
	BoolEmitter is hasUnmatchedIo;

	## Emits the summary footer text for the Disk Status tab.
	TextEmitter is summary;

	## Returns the time-window controller bound by the Disk Status footer bar.
	Function of IChartWindowCoordinator is windowControl();
}
