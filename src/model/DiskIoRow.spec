#! Package specLangSpectate:model
#! Immutable display payload for a block-device I/O card.

## View payload emitted to the Disk Status tab's unmatched Disk I/O section.
Class is DiskIoRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	local String is _device: '';
	local String is _heading: '';
	local String is _ratesText: '';
	local String is _totalsText: '';
	local Float is _activityRatio: 0.0;

	## Initializes an immutable [DiskIoRow].
	replace Function is init(
		String is device: '',
		String is heading: '',
		String is ratesText: '',
		String is totalsText: '',
		Float is activityRatio: 0.0
	){
		_device: device;
		_heading: heading;
		_ratesText: ratesText;
		_totalsText: totalsText;
		_activityRatio: activityRatio;
	}

	## Raw block device name (e.g. `'nvme0n1'` or `'sda'`).
	Function of String is device(){ _device }

	## Formatted section heading (e.g. `'I/O (nvme0n1)'`).
	Function of String is heading(){ _heading }

	## Formatted read/write throughput string.
	Function of String is ratesText(){ _ratesText }

	## Formatted cumulative read/write totals string.
	Function of String is totalsText(){ _totalsText }

	## Normalized I/O busy ratio in `0.0..1.0`.
	Function of Float is activityRatio(){ _activityRatio }
}
