#! Package specLangSpectate:model
#! Pre-formatted display payload for a partition GroupBox with its associated disk I/O stats.

## View payload for a single partition on the Disk Status tab, bundling optional matched I/O metrics.
Class is DiskVolumeRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	String is mount: '';
	String is subtitle: '';
	String is usageText: '';
	Float is usedRatio: 0.0;
	Boolean is hasIo: false;
	String is ioDevice: '';
	String is ioHeading: '';
	String is ioRatesText: '';
	String is ioTotalsText: '';
	Float is ioActivityRatio: 0.0;
}
