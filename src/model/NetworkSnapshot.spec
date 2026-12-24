#! Package specLangSpectate:model
#! Plain data snapshot of host status and network interface counters.

## Thread-safe payload passed from the background sampler to the UI thread.
Class is NetworkSnapshot{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [HostStatus, NetInterfaceStats]]
	];

	## Live host uptime and 1/5/15-minute load averages.
	HostStatus is hostStatus: ();
	## Cumulative receive/transmit byte counters for non-loopback interfaces.
	Array of NetInterfaceStats is interfaces: Array();
	## Monotonic sample timestamp in milliseconds.
	Int is sampledAtMs: 0;
}
