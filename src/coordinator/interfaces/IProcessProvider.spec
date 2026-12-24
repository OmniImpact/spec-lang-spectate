#! Package specLangSpectate:coordinator:interfaces
#! Outbound port for enumerating running OS processes and sending control actions.

## Narrow port returning OS process snapshots, telemetry, and process control capabilities.
Interface is IProcessProvider{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [ProcessAction, ProcessInfo]]
	];

	## Returns a snapshot of currently running processes.
	##
	## @return: List of [ProcessInfo] entries.
	Function of Array of ProcessInfo is listProcesses();

	## Returns current resident memory (KiB) for [pid].
	##
	## @param pid: Target process ID.
	## @return: Resident memory in KiB.
	## @fallback: Returns `0` if unavailable.
	Function of Int is pidMemoryKb(Int is pid);

	## Returns cumulative CPU time (microseconds) for [pid].
	##
	## @param pid: Target process ID.
	## @return: Cumulative CPU time in microseconds.
	## @fallback: Returns `0` if unavailable.
	Function of Int is pidCpuTimeUs(Int is pid);

	## Returns `true` if [action] is supported on this OS.
	##
	## @param action: Process control action to query.
	## @return: `true` if supported by the host OS.
	Function of Boolean is supportsAction(ProcessAction is action);

	## Sends process-control [action] to [pid].
	##
	## @param pid: Target process ID.
	## @param action: Process control action to dispatch.
	## @return: `true` if the OS accepted the signal/action.
	Function of Boolean is sendAction(Int is pid, ProcessAction is action);

	## Returns the current Spectate process ID.
	##
	## @return: Current process ID.
	Function of Int is selfPid();

	## Returns the number of logical CPU threads available on this system.
	##
	## @return: Logical CPU thread count.
	Function of Int is threadCount();

	## Returns the current OS username.
	##
	## @return: Active OS username, or empty string if unavailable.
	Function of String is currentUser();

	## Returns `true` if the current user can inspect metrics for [pid].
	Function of Boolean is canInspectPid(Int is pid);

	## Returns cumulative `[readBytes, writeBytes]` I/O counters for [pid], or empty array if unavailable.
	Function of Array of Int is pidIoBytes(Int is pid);

	## Returns live GPU utilization percentage (`0..100`) for [pid], or `-1` if unavailable.
	Function of Int is pidGpuPct(Int is pid);

	## Returns extended details `[exePath, startTimeMs, priority, handles]` for [pid], or empty array.
	Function of Array of String is pidDetails(Int is pid);
}
