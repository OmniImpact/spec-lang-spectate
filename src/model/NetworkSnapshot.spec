#! Package specLangSpectate:model
#! Immutable snapshot of host status and network interface counters.

## Thread-safe payload passed from the background sampler to the UI thread.
Class is NetworkSnapshot{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [HostStatus, NetInterfaceStats]]
	];

	local HostStatus is _hostStatus: ();
	local Array of NetInterfaceStats is _interfaces: Array();
	local Int is _sampledAtMs: 0;

	## Initializes an immutable [NetworkSnapshot].
	replace Function is init(
		HostStatus is hostStatus: (),
		Array of NetInterfaceStats is interfaces: Array(),
		Int is sampledAtMs: 0
	){
		_hostStatus: hostStatus;
		_interfaces: interfaces;
		_sampledAtMs: sampledAtMs;
	}

	## Live host uptime and 1/5/15-minute load averages.
	Function of HostStatus is hostStatus(){ _hostStatus }

	## Cumulative receive/transmit byte counters for non-loopback interfaces.
	Function of Array of NetInterfaceStats is interfaces(){ _interfaces }

	## Monotonic sample timestamp in milliseconds.
	Function of Int is sampledAtMs(){ _sampledAtMs }
}
