#! Package specLangSpectate:model
#! Plain snapshot of cumulative per-core CPU tick counters.

## Thread-safe payload passed from the background sampler to the UI thread.
Class is CoreCpuSnapshot{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'struct', Array]
	];

	## Cumulative total CPU ticks per logical core (`user + nice + system + idle + iowait + irq + softirq + steal`).
	Array of Int is coreTotals: Array();
	## Cumulative idle CPU ticks per logical core (`idle + iowait`).
	Array of Int is coreIdles: Array();
	## Monotonic sample timestamp in milliseconds.
	Int is sampledAtMs: 0;
}
