#! Package specLangSpectate:util
#! Live [IProcessProvider] adapter backed by [Process:listProcesses].

## Enumerates running OS processes and dispatches signals via `base:sys:Process`.
Class of IProcessProvider is SystemProcessProvider{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [Process, ProcessAction, ProcessInfo]],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessProvider]
	];

	local Process is proc: ();

	## Returns a live snapshot of currently running OS processes.
	##
	## @return: List of [ProcessInfo] entries.
	replace Function of Array of ProcessInfo is listProcesses(){
		return proc:listProcesses();
	}

	## Returns current resident memory (KB) for [pid].
	##
	## @param pid: Target process ID.
	## @return: Resident memory in KiB, or `0` if unavailable.
	replace Function of Int is pidMemoryKb(Int is pid){
		return proc:pidMemoryKb(pid: pid);
	}

	## Returns cumulative CPU time (microseconds) for [pid].
	##
	## @param pid: Target process ID.
	## @return: Cumulative CPU time in microseconds, or `0` if unavailable.
	replace Function of Int is pidCpuTimeUs(Int is pid){
		return proc:pidCpuTimeUs(pid: pid);
	}

	## Returns `true` if [action] is supported on the current OS.
	##
	## @param action: Process control action to query.
	## @return: `true` if supported by the host OS.
	replace Function of Boolean is supportsAction(ProcessAction is action){
		return proc:supportsAction(action: action);
	}

	## Sends process-control [action] to [pid].
	##
	## @param pid: Target process ID.
	## @param action: Process control action to send.
	## @return: `true` if the OS accepted the action.
	replace Function of Boolean is sendAction(Int is pid, ProcessAction is action){
		return proc:sendAction(pid: pid, action: action);
	}

	## Returns the current Spectate process ID.
	##
	## @return: Current process ID.
	replace Function of Int is selfPid(){
		return proc:getPid();
	}

	## Returns the logical CPU thread count.
	##
	## @return: Number of logical CPU threads.
	replace Function of Int is threadCount(){
		return proc:threadCount();
	}

	## Returns the current OS username from standard environment variables.
	##
	## @return: Active OS username, or empty string if unset.
	replace Function of String is currentUser(){
		local String is u: proc:getEnv(key: 'USER', default: '');
		if { u:length() > 0 } then { return u; }
		local String is l: proc:getEnv(key: 'LOGNAME', default: '');
		if { l:length() > 0 } then { return l; }
		return proc:getEnv(key: 'USERNAME', default: '');
	}

	replace Function of Boolean is canInspectPid(Int is pid){
		return proc:canInspectPid(pid: pid);
	}

	replace Function of Array of Int is pidIoBytes(Int is pid){
		return proc:pidIoBytes(pid: pid);
	}

	replace Function of Int is pidGpuPct(Int is pid){
		return proc:pidGpuPct(pid: pid);
	}

	replace Function of Array of String is pidDetails(Int is pid){
		return proc:pidDetails(pid: pid);
	}
}
