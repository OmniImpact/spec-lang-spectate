#! Package specLangSpectate:model
#! Immutable snapshot of running processes and their sampled metrics.

## Thread-safe payload passed from the background sampler to the UI thread.
Class is ProcessSnapshot{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', ProcessInfo]
	];

	local Array of ProcessInfo is _procs: Array();
	local Array of Int is _cpuUs: Array();
	local Array of Int is _memKb: Array();
	local Array of Boolean is _inspectable: Array();
	local Int is _sampledAtMs: 0;

	## Initializes an immutable [ProcessSnapshot].
	replace Function is init(
		Array of ProcessInfo is procs: Array(),
		Array of Int is cpuUs: Array(),
		Array of Int is memKb: Array(),
		Array of Boolean is inspectable: Array(),
		Int is sampledAtMs: 0
	){
		_procs: procs;
		_cpuUs: cpuUs;
		_memKb: memKb;
		_inspectable: inspectable;
		_sampledAtMs: sampledAtMs;
	}

	## Snapshot of currently running OS processes.
	Function of Array of ProcessInfo is procs(){ _procs }

	## Cumulative CPU time in microseconds parallel to [procs].
	Function of Array of Int is cpuUs(){ _cpuUs }

	## Resident set size in KiB parallel to [procs].
	Function of Array of Int is memKb(){ _memKb }

	## Whether the current user has permission to inspect each PID.
	Function of Array of Boolean is inspectable(){ _inspectable }

	## Monotonic sample timestamp in milliseconds.
	Function of Int is sampledAtMs(){ _sampledAtMs }
}
