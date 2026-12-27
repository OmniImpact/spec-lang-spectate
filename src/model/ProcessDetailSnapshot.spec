#! Package specLangSpectate:model
#! Immutable per-PID telemetry and metadata snapshot for a mini process monitor window.

## Captures one background sample for a single monitored process ID (and optional descendants).
Class is ProcessDetailSnapshot{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	local Int is _pid: 0;
	local Boolean is _alive: true;
	local String is _name: '';
	local String is _user: '';
	local String is _group: '';
	local Int is _ppid: 0;
	local String is _exePath: '';
	local Int is _startTimeMs: 0;
	local Int is _priority: 0;
	local Int is _handles: 0;
	local Int is _directChildren: 0;
	local Int is _cpuUs: 0;
	local Int is _memKb: 0;
	local Int is _gpuPct: -1;
	local Int is _ioReadBytes: 0;
	local Int is _ioWriteBytes: 0;
	local Boolean is _hasIo: false;
	local Boolean is _isGroup: false;
	local [ProcessDetailSnapshot] is _children: [];
	local Int is _sampledAtMs: 0;

	## Initializes an immutable [ProcessDetailSnapshot].
	replace Function is init(
		Int is pid: 0,
		Boolean is alive: true,
		String is name: '',
		String is user: '',
		String is group: '',
		Int is ppid: 0,
		String is exePath: '',
		Int is startTimeMs: 0,
		Int is priority: 0,
		Int is handles: 0,
		Int is directChildren: 0,
		Int is cpuUs: 0,
		Int is memKb: 0,
		Int is gpuPct: -1,
		Int is ioReadBytes: 0,
		Int is ioWriteBytes: 0,
		Boolean is hasIo: false,
		Boolean is isGroup: false,
		[ProcessDetailSnapshot] is children: [],
		Int is sampledAtMs: 0
	){
		_pid: pid;
		_alive: alive;
		_name: name;
		_user: user;
		_group: group;
		_ppid: ppid;
		_exePath: exePath;
		_startTimeMs: startTimeMs;
		_priority: priority;
		_handles: handles;
		_directChildren: directChildren;
		_cpuUs: cpuUs;
		_memKb: memKb;
		_gpuPct: gpuPct;
		_ioReadBytes: ioReadBytes;
		_ioWriteBytes: ioWriteBytes;
		_hasIo: hasIo;
		_isGroup: isGroup;
		_children: children;
		_sampledAtMs: sampledAtMs;
	}

	## Process ID.
	Function of Int is pid(){ _pid }
	## Whether the process is still running.
	Function of Boolean is alive(){ _alive }
	## Process display name.
	Function of String is name(){ _name }
	## Owning user name.
	Function of String is user(){ _user }
	## Owning group name.
	Function of String is group(){ _group }
	## Parent process ID.
	Function of Int is ppid(){ _ppid }
	## Executable path (when readable).
	Function of String is exePath(){ _exePath }
	## Process start timestamp in milliseconds.
	Function of Int is startTimeMs(){ _startTimeMs }
	## Scheduling priority / nice value.
	Function of Int is priority(){ _priority }
	## Open file descriptor / handle count.
	Function of Int is handles(){ _handles }
	## Direct child process count.
	Function of Int is directChildren(){ _directChildren }
	## Cumulative CPU time in microseconds.
	Function of Int is cpuUs(){ _cpuUs }
	## Resident memory in KiB.
	Function of Int is memKb(){ _memKb }
	## Per-PID GPU utilization percentage (`-1` when unavailable).
	Function of Int is gpuPct(){ _gpuPct }
	## Cumulative bytes read.
	Function of Int is ioReadBytes(){ _ioReadBytes }
	## Cumulative bytes written.
	Function of Int is ioWriteBytes(){ _ioWriteBytes }
	## Whether per-PID I/O counters are available.
	Function of Boolean is hasIo(){ _hasIo }
	## Whether this snapshot aggregates a process subtree.
	Function of Boolean is isGroup(){ _isGroup }
	## Immutable descendant snapshots when [isGroup] is `true`.
	Function of [ProcessDetailSnapshot] is children(){ _children }
	## Monotonic sample timestamp in milliseconds.
	Function of Int is sampledAtMs(){ _sampledAtMs }
}
