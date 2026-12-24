#! Package specLangSpectate:coordinator:interfaces
#! Outbound port for sampling CPU package temperature.

## Platform-agnostic port for reading CPU package temperature in degrees Celsius.
Interface is ICpuTempProvider{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	## Returns current CPU package temperature in °C, or `-1.0` if unavailable.
	Function of Float is sampleC();
}
