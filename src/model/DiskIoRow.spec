#! Package specLangSpectate:model
#! Pre-formatted display payload for a block-device I/O card.

## View payload emitted to the Disk Status tab's unmatched Disk I/O section.
Class is DiskIoRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	## Raw block device name (e.g. `'nvme0n1'` or `'sda'`).
	String is device: '';
	## Formatted section heading (e.g. `'I/O (nvme0n1)'`).
	String is heading: '';
	## Formatted read/write throughput string (e.g. `'R 12.4 MB/s · W 3.1 MB/s'`).
	String is ratesText: '';
	## Formatted cumulative read/write totals string.
	String is totalsText: '';
	## Normalized I/O busy ratio in `0.0..1.0` for the progress bar.
	Float is activityRatio: 0.0;
}
