#! Package specLangSpectate:util
#! Live [ICoreCpuProvider] adapter backed by `base:sys:SystemStats:coreCpu()`.

## Implements [ICoreCpuProvider] via the cross-platform [SystemStats] ABI.
Class of ICoreCpuProvider is SystemCoreCpuReader{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'sys', [CoreCpuStats, SystemStats, as Time()]],
		['specLangSpectate', 'coordinator', 'interfaces', ICoreCpuProvider],
		['specLangSpectate', 'model', CoreCpuSnapshot]
	];

	local SystemStats is stats: ();

	## Samples per-core `(total, idle)` tick counters via [SystemStats:coreCpu].
	##
	## @return: Per-core cumulative tick snapshot with monotonic timestamp.
	replace Function of CoreCpuSnapshot is sample(){
		local Int is nowMs: Time:monotonicMs();
		local CoreCpuStats is s: stats:coreCpu();
		return CoreCpuSnapshot(coreTotals: s:coreTotals, coreIdles: s:coreIdles, sampledAtMs: nowMs);
	}
}
