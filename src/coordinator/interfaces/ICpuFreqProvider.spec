#! Package specLangSpectate:coordinator:interfaces
#! Narrow outbound port for reading live CPU clock frequency in MHz.

## Supplies the current CPU clock frequency in MHz (`< 0` when unavailable).
Interface is ICpuFreqProvider{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	## Samples the current CPU clock frequency in MHz.
	##
	## @return: Live clock frequency in MHz, or `-1` if unavailable on this host.
	Function of Int is sampleMhz();
}
