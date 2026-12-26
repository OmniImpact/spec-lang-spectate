#! Package specLangSpectate:model
#! Immutable per-PID telemetry and metadata snapshot for a mini process monitor window.

## Captures one background sample for a single monitored process ID (and optional descendants).
Class is ProcessDetailSnapshot{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'struct', Array]
	];

	Int is pid: 0;
	Boolean is alive: true;
	String is name: '';
	String is user: '';
	String is group: '';
	Int is ppid: 0;
	String is exePath: '';
	Int is startTimeMs: 0;
	Int is priority: 0;
	Int is handles: 0;
	Int is threads: 0;
	Int is directChildren: 0;
	Int is cpuUs: 0;
	Int is memKb: 0;
	Int is gpuPct: -1;
	Int is ioReadBytes: 0;
	Int is ioWriteBytes: 0;
	Boolean is hasIo: false;
	Boolean is isGroup: false;
	Array of ProcessDetailSnapshot is children: Array();
	Int is sampledAtMs: 0;
}
