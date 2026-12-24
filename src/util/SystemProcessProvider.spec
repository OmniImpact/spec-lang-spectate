#! Package specLangSpectate:util
#! Live [IProcessProvider] adapter backed by [Process:listProcesses].

## Enumerates running OS processes via `base:sys:Process`.
Class of IProcessProvider is SystemProcessProvider{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [Process, ProcessAction, ProcessInfo]],
		['specLangSpectate', 'coordinator', 'interfaces', IProcessProvider]
	];

	## Returns a live snapshot of currently running OS processes.
	replace Function of Array of ProcessInfo is listProcesses(){
		Process():listProcesses()
	}

	## Returns current resident memory (KB) for [pid].
	replace Function of Int is pidMemoryKb(Int is pid){
		Process():pidMemoryKb(pid: pid)
	}

	## Returns cumulative CPU time (microseconds) for [pid].
	replace Function of Int is pidCpuTimeUs(Int is pid){
		Process():pidCpuTimeUs(pid: pid)
	}

	## Returns `true` if [action] is supported on the current OS.
	replace Function of Boolean is supportsAction(ProcessAction is action){
		Process():supportsAction(action: action)
	}

	## Sends process-control [action] to [pid].
	replace Function of Boolean is sendAction(Int is pid, ProcessAction is action){
		Process():sendAction(pid: pid, action: action)
	}

	## Returns the current Spectate process ID.
	replace Function of Int is selfPid(){ Process():getPid() }

	## Returns the logical CPU thread count.
	replace Function of Int is threadCount(){ Process():threadCount() }

	## Returns the current OS username from standard environment variables.
	replace Function of String is currentUser(){
		local Process is proc: ();
		local String is u: proc:getEnv(key: 'USER', default: '');
		if { u:length() > 0 } then { return u; }
		local String is l: proc:getEnv(key: 'LOGNAME', default: '');
		if { l:length() > 0 } then { return l; }
		return proc:getEnv(key: 'USERNAME', default: '');
	}
}
