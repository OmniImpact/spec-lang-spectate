#! Package specLangSpectate:util
#! Live [ISystemNetworkProvider] adapter backed by `base:sys:SystemStats`.

## Implements [ISystemNetworkProvider] using [SystemStats:hostStatus] and [SystemStats:network].
Class of ISystemNetworkProvider is SystemNetworkProvider{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [HostStatus, NetInterfaceStats, SystemStats]],
		['specLangSpectate', 'coordinator', 'interfaces', ISystemNetworkProvider]
	];

	local SystemStats is stats: ();

	## Returns live host uptime and load averages.
	##
	## @return: Latest [HostStatus] snapshot.
	replace Function of HostStatus is hostStatus(){
		return stats:hostStatus();
	}

	## Returns cumulative counters and link status for non-loopback interfaces.
	##
	## @return: List of [NetInterfaceStats] snapshots.
	replace Function of Array of NetInterfaceStats is network(){
		return stats:network();
	}
}
