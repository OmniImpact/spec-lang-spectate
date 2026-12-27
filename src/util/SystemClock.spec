#! Package specLangSpectate:util
#! Production monotonic clock adapter implementing [IClock].

## Delegates monotonic millisecond reads to `base:sys:Time`.
Class of IClock is SystemClock{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'sys', as Time()],
		['specLangSpectate', 'coordinator', 'interfaces', IClock]
	];

	## Returns the host monotonic clock timestamp in milliseconds.
	replace Function of Int is monotonicMs(){
		return Time:monotonicMs();
	}
}
