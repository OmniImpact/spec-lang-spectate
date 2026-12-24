#! Package specLangSpectate:coordinator:interfaces
#! Narrow capability contract for the Disk Status tab.

## Drives partition GroupBoxes (with matched block-device I/O) and the disk summary footer.
Interface is IDiskCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, ListEmitter, TextEmitter]],
		['specLangSpectate', 'model', [DiskIoRow, DiskVolumeRow]]
	];

	## Emits formatted partition cards with matched I/O metrics.
	Function of ListEmitter of DiskVolumeRow is volumes();

	## Emits I/O cards for block devices that did not match any mounted partition.
	Function of ListEmitter of DiskIoRow is unmatchedIo();

	## Emits `true` when at least one unmatched block device has I/O counters.
	Function of BoolEmitter is hasUnmatchedIo();

	## Emits the summary footer text for the Disk Status tab.
	Function of TextEmitter is summary();
}
