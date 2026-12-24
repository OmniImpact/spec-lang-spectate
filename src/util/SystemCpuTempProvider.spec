#! Package specLangSpectate:util
#! Live [ICpuTempProvider] adapter backed by `base:sys:SystemStats`.

## Implements [ICpuTempProvider] using [SystemStats:cpuTempC].
Class of ICpuTempProvider is SystemCpuTempProvider{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'sys', SystemStats],
		['specLangSpectate', 'coordinator', 'interfaces', ICpuTempProvider]
	];

	local SystemStats is stats: ();

	replace Function of Float is sampleC(){
		return stats:cpuTempC();
	}
}
