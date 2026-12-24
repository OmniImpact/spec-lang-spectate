#! Package specLangSpectate:model
#! Pre-formatted display payload for a block-device I/O card.

## View payload emitted to the Disk Status tab's Disk I/O GroupBox.
Class is DiskIoRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	String is device: '';
	String is heading: '';
	String is ratesText: '';
	String is totalsText: '';
	Float is activityRatio: 0.0;
}
