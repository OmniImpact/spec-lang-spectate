#! Package specLangSpectate:coordinator:interfaces
#! Outbound monotonic clock port keeping coordinators deterministic and testable.

## Supplies monotonic millisecond timestamps to coordinators and samplers.
Interface is IClock{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	## Returns the current monotonic timestamp in milliseconds.
	Function of Int is monotonicMs();
}
