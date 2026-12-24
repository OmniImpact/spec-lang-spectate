#! Package specLangSpectate:util
#! Live [ICpuFreqProvider] adapter backed by `base:sys:SystemStats`.

## Implements [ICpuFreqProvider] using [SystemStats:cpuFreqMhz].
Class of ICpuFreqProvider is SystemCpuFreqProvider{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'sys', SystemStats],
		['specLangSpectate', 'coordinator', 'interfaces', ICpuFreqProvider]
	];

	local SystemStats is stats: ();

	## Returns the latest CPU clock frequency in MHz.
	##
	## @return: CPU clock frequency in MHz.
	## @fallback: Returns `-1` when no frequency counter is available.
	replace Function of Int is sampleMhz(){
		return stats:cpuFreqMhz();
	}
}
