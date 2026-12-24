#! Package specLangSpectate:model
#! Plain data snapshot of mounted partitions and block-device I/O counters.

## Thread-safe payload passed from the background sampler to the UI thread.
Class is DiskSnapshot{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [DiskIoStats, DiskPartition]]
	];

	Array of DiskPartition is partitions: Array();
	Array of DiskIoStats is ioStats: Array();
	Int is sampledAtMs: 0;
}
