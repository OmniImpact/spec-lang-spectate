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

	## Returns the latest CPU package temperature in °C.
	##
	## @return: CPU package temperature in degrees Celsius.
	## @fallback: Returns `-1.0` when no thermal sensor is available.
	replace Function of Float is sampleC(){
		return stats:cpuTempC();
	}
}
