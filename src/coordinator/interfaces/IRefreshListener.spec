#! Package specLangSpectate:coordinator:interfaces
#! Outbound notification port invoked when the active refresh interval changes.

## Allows [ShellCoordinator] to broadcast refresh-rate updates without loose closures.
Interface is IRefreshListener{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	## Called when the user selects a new polling interval [ms].
	Function is onRefreshMsChanged(Int is ms);
}
