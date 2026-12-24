#! Package specLangSpectate:coordinator:interfaces
#! Outbound port for sampling live host status and network interface counters.

## Narrow port returning host uptime/load and network interface telemetry.
Interface is ISystemNetworkProvider{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [HostStatus, NetInterfaceStats]]
	];

	## Returns current host uptime and load averages.
	##
	## @return: Latest [HostStatus] snapshot.
	Function of HostStatus is hostStatus();

	## Returns cumulative counters and link status for non-loopback interfaces.
	##
	## @return: List of [NetInterfaceStats] snapshots.
	Function of Array of NetInterfaceStats is network();
}
