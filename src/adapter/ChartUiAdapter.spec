#! Package specLangSpectate:adapter
#! View-layer adapter converting UI-agnostic [ChartSeriesData] emitters to `base:chart:ChartSeries`.

## Owns reactive subscriptions mapping [ChartSeriesData] streams to styled [ChartSeries] streams.
Class is ChartUiAdapter{
	replace [String] is namespace: ['specLangSpectate', 'adapter'];

	merge [[String]] is using: [
		['base', 'chart', [ChartColor, ChartSeries, ChartViewport]],
		['base', 'signal', [ListEmitter, SignalBag]],
		['base', 'struct', Array],
		['specLangSpectate', 'model', [ChartSeriesData, ChartSeriesRole]]
	];

	local SignalBag is bag: ();
	local Int is slotSeq: 0;

	local held Function of ChartColor is colorForRole(ChartSeriesRole is role, Int is index){
		return match(on: role, when: [
			ChartSeriesRole:CPU_CORE:    { ChartViewport:paletteAt(idx: index) },
			ChartSeriesRole:MEM_USED:    { ChartColor:PASSIVE },
			ChartSeriesRole:MEM_BUFFERS: { ChartColor:ALERT },
			ChartSeriesRole:MEM_CACHED:  { ChartColor:POSITIVE },
			ChartSeriesRole:GPU_USAGE:   { ChartColor:MUTED },
			ChartSeriesRole:GPU_MEM:     { ChartColor:MUTED },
			ChartSeriesRole:IO_READ:     { ChartColor:POSITIVE },
			ChartSeriesRole:IO_WRITE:    { ChartColor:ALERT },
			ChartSeriesRole:NET_RX:      { ChartColor:PASSIVE },
			ChartSeriesRole:NET_TX:      { ChartColor:ALERT }
		]);
	}

	local held Function of [ChartSeries] is convert([ChartSeriesData] is items, Int is fillAlpha, Float is strokeWidthPt){
		local [ChartSeries] is out: [];
		times items:length() { (Int is i)
			local ChartSeriesData is item: items:get(index: i);
			local Array of Float is vals: Array();
			local [Float] is srcVals: item:values();
			times srcVals:length() { (Int is j)
				vals:add(item: srcVals:get(index: j, default: 0.0));
			}
			out:push(item: ChartSeries(
				name: item:name(),
				values: vals,
				color: ChartUiAdapter:colorForRole(role: item:role(), index: i),
				fillAlpha: fillAlpha,
				strokeWidthPt: strokeWidthPt
			));
		}
		return out;
	}

	## Returns a reactive [ChartSeries] emitter mapped from [source] and tracked in this adapter's [SignalBag].
	##
	## @param source: UI-agnostic [ChartSeriesData] list emitter.
	## @param fillAlpha: Series fill opacity byte (`0..255`).
	## @param strokeWidthPt: Series line width in points.
	## @return: Derived `ListEmitter of ChartSeries` kept in sync until [dispose] is called.
	Function of ListEmitter of ChartSeries is map(
		ListEmitter of ChartSeriesData is source,
		Int is fillAlpha: 44,
		Float is strokeWidthPt: 1.8
	){
		local ListEmitter of ChartSeries is target: (initial: ChartUiAdapter:convert(
			items: source:current(), fillAlpha: fillAlpha, strokeWidthPt: strokeWidthPt
		));
		slotSeq: slotSeq + 1;
		bag:track(slot: "series_{{slotSeq}}", emitter: source, collector: source:collect(
			onEmit: local Function([ChartSeriesData] is items){
				target:emit(value: ChartUiAdapter:convert(
					items: items, fillAlpha: fillAlpha, strokeWidthPt: strokeWidthPt
				));
			}
		));
		return target;
	}

	## Releases all signal subscriptions owned by this adapter.
	Function is dispose(){
		bag:clear();
	}
}
