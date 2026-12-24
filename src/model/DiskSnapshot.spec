#! Package specLangSpectate:model
#! Plain data snapshot of mounted partitions and block-device I/O counters.

## Thread-safe payload passed from the background sampler to the UI thread.
Class is DiskSnapshot{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [DiskIoStats, DiskPartition]]
	];

	## Mounted filesystem partitions sampled from the host OS.
	Array of DiskPartition is partitions: Array();
	## Cumulative block-device I/O counters sampled from the host OS.
	Array of DiskIoStats is ioStats: Array();
	## Monotonic sample timestamp in milliseconds.
	Int is sampledAtMs: 0;
}
