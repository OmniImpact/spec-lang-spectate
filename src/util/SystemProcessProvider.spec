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
}
