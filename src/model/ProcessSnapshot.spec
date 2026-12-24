#! Package specLangSpectate:model
#! Plain data snapshot of running processes and their sampled metrics.

## Thread-safe payload passed from the background sampler to the UI thread.
Class is ProcessSnapshot{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', ProcessInfo]
	];

	## Snapshot of currently running OS processes.
	Array of ProcessInfo is procs: Array();
	## Cumulative CPU time in microseconds parallel to [procs].
	Array of Int is cpuUs: Array();
	## Resident set size in KiB parallel to [procs].
	Array of Int is memKb: Array();
	## Whether the current user has permission to inspect each PID, parallel to [procs].
	Array of Boolean is inspectable: Array();
	## Monotonic sample timestamp in milliseconds.
	Int is sampledAtMs: 0;
}
