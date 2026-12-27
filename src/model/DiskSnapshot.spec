#! Package specLangSpectate:model
#! Immutable snapshot of mounted partitions and block-device I/O counters.

## Thread-safe payload passed from the background sampler to the UI thread.
Class is DiskSnapshot{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'struct', Array],
		['base', 'sys', [DiskIoStats, DiskPartition]]
	];

	local Array of DiskPartition is _partitions: Array();
	local Array of DiskIoStats is _ioStats: Array();
	local Int is _sampledAtMs: 0;

	## Initializes an immutable [DiskSnapshot].
	replace Function is init(
		Array of DiskPartition is partitions: Array(),
		Array of DiskIoStats is ioStats: Array(),
		Int is sampledAtMs: 0
	){
		_partitions: partitions;
		_ioStats: ioStats;
		_sampledAtMs: sampledAtMs;
	}

	## Mounted filesystem partitions sampled from the host OS.
	Function of Array of DiskPartition is partitions(){ _partitions }

	## Cumulative block-device I/O counters sampled from the host OS.
	Function of Array of DiskIoStats is ioStats(){ _ioStats }

	## Monotonic sample timestamp in milliseconds.
	Function of Int is sampledAtMs(){ _sampledAtMs }
}
