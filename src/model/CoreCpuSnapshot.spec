#! Package specLangSpectate:model
#! Immutable snapshot of cumulative per-core CPU tick counters.

## Thread-safe payload passed from the background sampler to the UI thread.
Class is CoreCpuSnapshot{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'struct', Array]
	];

	local Array of Int is _coreTotals: Array();
	local Array of Int is _coreIdles: Array();
	local Int is _sampledAtMs: 0;

	## Initializes an immutable [CoreCpuSnapshot].
	replace Function is init(
		Array of Int is coreTotals: Array(),
		Array of Int is coreIdles: Array(),
		Int is sampledAtMs: 0
	){
		_coreTotals: coreTotals;
		_coreIdles: coreIdles;
		_sampledAtMs: sampledAtMs;
	}

	## Cumulative total CPU ticks per logical core.
	Function of Array of Int is coreTotals(){ _coreTotals }

	## Cumulative idle CPU ticks per logical core.
	Function of Array of Int is coreIdles(){ _coreIdles }

	## Monotonic sample timestamp in milliseconds.
	Function of Int is sampledAtMs(){ _sampledAtMs }
}
