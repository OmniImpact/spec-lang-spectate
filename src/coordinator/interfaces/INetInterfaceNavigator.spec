#! Package specLangSpectate:coordinator:interfaces
#! Outbound port for opening a per-interface network mini-monitor window.

## Decouples [SystemNetworkCoordinator] from secondary window management.
Interface is INetInterfaceNavigator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	## Opens a mini-monitor window for network interface [name].
	Function is openInterfaceMonitor(String is name);
}
