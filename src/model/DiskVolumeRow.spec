#! Package specLangSpectate:model
#! Reactive display row model for a partition GroupBox with its associated disk I/O stats.

## Stable row object whose field emitters update in place without rebuilding `ListColumn` widgets.
Class is DiskVolumeRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, FloatEmitter, ListEmitter, TextEmitter]],
		['specLangSpectate', 'model', ChartSeriesData]
	];

	local String is _mount: '';

	## Reactive device and filesystem subtitle.
	TextEmitter is subtitle: (initial: '');
	## Reactive capacity usage text.
	TextEmitter is usageText: (initial: '');
	## Reactive used capacity ratio in `0.0..1.0`.
	FloatEmitter is usedRatio: (initial: 0.0);
	## Reactive used capacity percentage in `0.0..100.0` for the arc gauge.
	FloatEmitter is usedPct: (initial: 0.0);
	## Reactive formatted used size text for the gauge fraction numerator.
	TextEmitter is usedShortLabel: (initial: '0.0 GB');
	## Reactive formatted total size text for the gauge fraction denominator.
	TextEmitter is totalShortLabel: (initial: '0.0 GB');
	## Reactive flag indicating whether matching block-device I/O stats are attached.
	BoolEmitter is hasIo: (initial: false);
	## Reactive matched block-device name (empty when [hasIo] is `false`).
	TextEmitter is ioDevice: (initial: '');
	## Reactive I/O sub-panel heading.
	TextEmitter is ioHeading: (initial: '');
	## Reactive read/write throughput string for the matched block device.
	TextEmitter is ioRatesText: (initial: '');
	## Reactive cumulative read/write totals for the matched block device.
	TextEmitter is ioTotalsText: (initial: '');
	## Reactive normalized I/O busy ratio in `0.0..1.0`.
	FloatEmitter is ioActivityRatio: (initial: 0.0);
	## Reactive rolling Read/Write MB/s series for this partition's line chart.
	ListEmitter of ChartSeriesData is ioSeries: ();
	## Reactive upper Y-axis bound in MB/s for the I/O line chart.
	FloatEmitter is ioMaxMb: (initial: 1.0);

	## Initializes a [DiskVolumeRow] with initial emitter values.
	replace Function is init(
		String is mount: '',
		String is subtitle: '',
		String is usageText: '',
		Float is usedRatio: 0.0,
		String is usedShortLabel: '0.0 GB',
		String is totalShortLabel: '0.0 GB',
		Boolean is hasIo: false,
		String is ioDevice: '',
		String is ioHeading: '',
		String is ioRatesText: '',
		String is ioTotalsText: '',
		Float is ioActivityRatio: 0.0,
		[ChartSeriesData] is ioSeries: [],
		Float is ioMaxMb: 1.0
	){
		_mount: mount;
		:subtitle: (initial: subtitle);
		:usageText: (initial: usageText);
		:usedRatio: (initial: usedRatio);
		usedPct: (initial: usedRatio * 100.0);
		:usedShortLabel: (initial: usedShortLabel);
		:totalShortLabel: (initial: totalShortLabel);
		:hasIo: (initial: hasIo);
		:ioDevice: (initial: ioDevice);
		:ioHeading: (initial: ioHeading);
		:ioRatesText: (initial: ioRatesText);
		:ioTotalsText: (initial: ioTotalsText);
		:ioActivityRatio: (initial: ioActivityRatio);
		:ioSeries: ();
		if { ioSeries:length() > 0 } then { :ioSeries:emit(value: ioSeries); }
		:ioMaxMb: (initial: ioMaxMb);
	}

	## Updates reactive emitters in place, emitting only values that changed.
	Function is update(
		String is subtitle,
		String is usageText,
		Float is usedRatio,
		String is usedShortLabel,
		String is totalShortLabel,
		Boolean is hasIo,
		String is ioDevice,
		String is ioHeading,
		String is ioRatesText,
		String is ioTotalsText,
		Float is ioActivityRatio,
		[ChartSeriesData] is ioSeries,
		Float is ioMaxMb
	){
		local Float is nextPct: usedRatio * 100.0;
		if { :subtitle:current() != subtitle } then { :subtitle:emit(value: subtitle); }
		if { :usageText:current() != usageText } then { :usageText:emit(value: usageText); }
		if { :usedRatio:current() != usedRatio } then { :usedRatio:emit(value: usedRatio); }
		if { usedPct:current() != nextPct } then { usedPct:emit(value: nextPct); }
		if { :usedShortLabel:current() != usedShortLabel } then { :usedShortLabel:emit(value: usedShortLabel); }
		if { :totalShortLabel:current() != totalShortLabel } then { :totalShortLabel:emit(value: totalShortLabel); }
		if { :hasIo:current() != hasIo } then { :hasIo:emit(value: hasIo); }
		if { :ioDevice:current() != ioDevice } then { :ioDevice:emit(value: ioDevice); }
		if { :ioHeading:current() != ioHeading } then { :ioHeading:emit(value: ioHeading); }
		if { :ioRatesText:current() != ioRatesText } then { :ioRatesText:emit(value: ioRatesText); }
		if { :ioTotalsText:current() != ioTotalsText } then { :ioTotalsText:emit(value: ioTotalsText); }
		if { :ioActivityRatio:current() != ioActivityRatio } then { :ioActivityRatio:emit(value: ioActivityRatio); }
		if { :ioMaxMb:current() != ioMaxMb } then { :ioMaxMb:emit(value: ioMaxMb); }
		:ioSeries:emit(value: ioSeries);
	}

	## Mount point title (e.g. `'/'`, `'/home'`, `'C:\'`).
	Function of String is mount(){ _mount }
}
