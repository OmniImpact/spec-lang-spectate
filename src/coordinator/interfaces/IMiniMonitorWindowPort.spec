#! Package specLangSpectate:coordinator:interfaces
#! Outbound port controlling an open mini-monitor native window.

## Allows mini-monitor coordinators to toggle pin/opacity and close without owning UI windows.
Interface is IMiniMonitorWindowPort{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['specLangSpectate', 'coordinator', 'interfaces', [IMiniMonitorCoordinator, INetMiniMonitorCoordinator]]
	];

	## Opens a native secondary window bound to process [mini] under registry [key].
	Function is openWindow(IMiniMonitorCoordinator is mini, String is key);

	## Opens a native secondary window bound to network interface [mini] under registry [key].
	Function is openNetWindow(INetMiniMonitorCoordinator is mini, String is key);

	## Applies borderless always-on-top move-lock state for [key].
	Function is setPinned(String is key, Boolean is pinned);

	## Applies window opacity percentage (`20..100`) for [key].
	Function is setOpacity(String is key, Int is percent);

	## Closes the secondary window associated with [key].
	Function is close(String is key);
}
