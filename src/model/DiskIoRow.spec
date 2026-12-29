#! Package specLangSpectate:model
#! Reactive display row model for a block-device I/O card.

## Stable row object whose field emitters update in place without rebuilding `ListColumn` widgets.
Class is DiskIoRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'signal', [FloatEmitter, TextEmitter]]
	];

	local String is _device: '';

	## Reactive section heading (e.g. `'I/O (nvme0n1)'`).
	TextEmitter is heading: (initial: '');
	## Reactive read/write throughput string.
	TextEmitter is ratesText: (initial: '');
	## Reactive cumulative read/write totals string.
	TextEmitter is totalsText: (initial: '');
	## Reactive normalized I/O busy ratio in `0.0..1.0`.
	FloatEmitter is activityRatio: (initial: 0.0);

	## Initializes a [DiskIoRow] with initial emitter values.
	replace Function is init(
		String is device: '',
		String is heading: '',
		String is ratesText: '',
		String is totalsText: '',
		Float is activityRatio: 0.0
	){
		_device: device;
		:heading: (initial: heading);
		:ratesText: (initial: ratesText);
		:totalsText: (initial: totalsText);
		:activityRatio: (initial: activityRatio);
	}

	## Updates reactive emitters in place, emitting only values that changed.
	Function is update(String is heading, String is ratesText, String is totalsText, Float is activityRatio){
		if { :heading:current() != heading } then { :heading:emit(value: heading); }
		if { :ratesText:current() != ratesText } then { :ratesText:emit(value: ratesText); }
		if { :totalsText:current() != totalsText } then { :totalsText:emit(value: totalsText); }
		if { :activityRatio:current() != activityRatio } then { :activityRatio:emit(value: activityRatio); }
	}

	## Raw block device name (e.g. `'nvme0n1'` or `'sda'`).
	Function of String is device(){ _device }
}
