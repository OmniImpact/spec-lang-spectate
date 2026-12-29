#! Package specLangSpectate:model
#! Reactive display row model for an unmounted disk partition.

## Stable row object showing available metadata and I/O rates for an unmounted partition.
Class is UnmountedPartitionRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'signal', TextEmitter]
	];

	local String is _device: '';

	## Reactive metadata summary (parent disk, media type, raw size).
	TextEmitter is infoText: (initial: '');

	## Reactive live I/O rates or status text.
	TextEmitter is ioRatesText: (initial: '');

	## Initializes an [UnmountedPartitionRow].
	replace Function is init(String is device: '', String is infoText: '', String is ioRatesText: ''){
		_device: device;
		:infoText: (initial: infoText);
		:ioRatesText: (initial: ioRatesText);
	}

	## Updates emitters in place, emitting only changed values.
	Function is update(String is infoText, String is ioRatesText){
		if { :infoText:current() != infoText } then { :infoText:emit(value: infoText); }
		if { :ioRatesText:current() != ioRatesText } then { :ioRatesText:emit(value: ioRatesText); }
	}

	## Device path (e.g. `'/dev/nvme0n1p1'`).
	Function of String is device(){ _device }
}
