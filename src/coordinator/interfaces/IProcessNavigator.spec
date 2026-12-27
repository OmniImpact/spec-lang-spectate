#! Package specLangSpectate:coordinator:interfaces
#! Outbound port for opening mini-monitor windows from process coordinators.

## Decouples [ProcessCoordinator] from secondary window lifecycle management.
Interface is IProcessNavigator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	## Opens a single-PID mini-monitor for [pid].
	Function is openMiniMonitor(Int is pid, String is name, String is user, String is group, Int is ppid);

	## Opens a subtree-aggregating group mini-monitor rooted at [pid].
	Function is openGroupMiniMonitor(Int is pid, String is name, String is user, String is group, Int is ppid);
}
