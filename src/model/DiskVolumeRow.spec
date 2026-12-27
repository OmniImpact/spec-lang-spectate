#! Package specLangSpectate:model
#! Immutable display payload for a partition GroupBox with its associated disk I/O stats.

## View payload for a single partition on the Disk Status tab, bundling optional matched I/O metrics.
Class is DiskVolumeRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	local String is _mount: '';
	local String is _subtitle: '';
	local String is _usageText: '';
	local Float is _usedRatio: 0.0;
	local Boolean is _hasIo: false;
	local String is _ioDevice: '';
	local String is _ioHeading: '';
	local String is _ioRatesText: '';
	local String is _ioTotalsText: '';
	local Float is _ioActivityRatio: 0.0;

	## Initializes an immutable [DiskVolumeRow].
	replace Function is init(
		String is mount: '',
		String is subtitle: '',
		String is usageText: '',
		Float is usedRatio: 0.0,
		Boolean is hasIo: false,
		String is ioDevice: '',
		String is ioHeading: '',
		String is ioRatesText: '',
		String is ioTotalsText: '',
		Float is ioActivityRatio: 0.0
	){
		_mount: mount;
		_subtitle: subtitle;
		_usageText: usageText;
		_usedRatio: usedRatio;
		_hasIo: hasIo;
		_ioDevice: ioDevice;
		_ioHeading: ioHeading;
		_ioRatesText: ioRatesText;
		_ioTotalsText: ioTotalsText;
		_ioActivityRatio: ioActivityRatio;
	}

	## Mount point title (e.g. `'/'`, `'/home'`, `'C:\'`).
	Function of String is mount(){ _mount }

	## Formatted device and filesystem subtitle.
	Function of String is subtitle(){ _subtitle }

	## Formatted capacity usage text.
	Function of String is usageText(){ _usageText }

	## Used capacity ratio in `0.0..1.0`.
	Function of Float is usedRatio(){ _usedRatio }

	## `true` when matching block-device I/O stats are attached.
	Function of Boolean is hasIo(){ _hasIo }

	## Matched block-device name (empty when [hasIo] is `false`).
	Function of String is ioDevice(){ _ioDevice }

	## Formatted I/O sub-panel heading.
	Function of String is ioHeading(){ _ioHeading }

	## Formatted read/write throughput string for the matched block device.
	Function of String is ioRatesText(){ _ioRatesText }

	## Formatted cumulative read/write totals for the matched block device.
	Function of String is ioTotalsText(){ _ioTotalsText }

	## Normalized I/O busy ratio in `0.0..1.0` for the matched block device.
	Function of Float is ioActivityRatio(){ _ioActivityRatio }
}
