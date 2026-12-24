#! Package specLangSpectate:model
#! Pre-formatted display payload for a partition GroupBox with its associated disk I/O stats.

## View payload for a single partition on the Disk Status tab, bundling optional matched I/O metrics.
Class is DiskVolumeRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	## Mount point title (e.g. `'/'`, `'/home'`, `'C:\'`).
	String is mount: '';
	## Formatted device and filesystem subtitle (e.g. `'/dev/nvme0n1p2 · ext4'`).
	String is subtitle: '';
	## Formatted capacity usage text (e.g. `'120.4 GB / 465.8 GB (25.8%)'`).
	String is usageText: '';
	## Used capacity ratio in `0.0..1.0` for the capacity progress bar.
	Float is usedRatio: 0.0;
	## `true` when matching block-device I/O stats are attached to this partition.
	Boolean is hasIo: false;
	## Matched block-device name (empty when [hasIo] is `false`).
	String is ioDevice: '';
	## Formatted I/O sub-panel heading (e.g. `'I/O (nvme0n1)'`).
	String is ioHeading: '';
	## Formatted read/write throughput string for the matched block device.
	String is ioRatesText: '';
	## Formatted cumulative read/write totals for the matched block device.
	String is ioTotalsText: '';
	## Normalized I/O busy ratio in `0.0..1.0` for the matched block device.
	Float is ioActivityRatio: 0.0;
}
