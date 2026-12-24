#! Package specLangSpectate:model
#! Plain data snapshot of running processes and their sampled metrics.

## Thread-safe payload passed from the background sampler to the UI thread.
Class is ProcessSnapshot{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', ProcessInfo]
	];

	Array of ProcessInfo is procs: Array();
	Array of Int is cpuUs: Array();
	Array of Int is memKb: Array();
	Int is sampledAtMs: 0;
}
