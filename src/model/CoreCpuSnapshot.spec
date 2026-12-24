#! Package specLangSpectate:model
#! Plain snapshot of cumulative per-core CPU tick counters.

## Thread-safe payload passed from the background sampler to [ActivityCoordinator].
Class is CoreCpuSnapshot{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'struct', Array]
	];

	Array of Int is coreTotals: Array();
	Array of Int is coreIdles: Array();
	Int is sampledAtMs: 0;
}
