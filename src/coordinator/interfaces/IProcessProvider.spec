#! Package specLangSpectate:coordinator:interfaces
#! Outbound port for enumerating running OS processes.

## Narrow port returning snapshots of running OS processes.
Interface is IProcessProvider{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [ProcessAction, ProcessInfo]]
	];

	## Returns a snapshot of currently running processes.
	Function of Array of ProcessInfo is listProcesses();

	## Returns current resident memory (KB) for [pid], or `0` if unavailable.
	Function of Int is pidMemoryKb(Int is pid);

	## Returns cumulative CPU time (microseconds) for [pid], or `0` if unavailable.
	Function of Int is pidCpuTimeUs(Int is pid);

	## Returns `true` if [action] is supported on this OS.
	Function of Boolean is supportsAction(ProcessAction is action);

	## Sends process-control [action] to [pid], returning `true` on success.
	Function of Boolean is sendAction(Int is pid, ProcessAction is action);

	## Returns the current Spectate process ID.
	Function of Int is selfPid();

	## Returns the number of logical CPU threads available on this system.
	Function of Int is threadCount();

	## Returns the current OS username (empty if unavailable).
	Function of String is currentUser();
}
