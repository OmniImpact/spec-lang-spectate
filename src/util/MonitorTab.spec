#! Package specLangSpectate:util
#! Tab identifiers and display labels for the system monitor.

## Top-level tabs displayed in the main tab container.
Enum of String is MonitorTab{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	PROCESS_TREE: 'Process Tree',
	PROCESS_GRID: 'Process Grid',
	ACTIVITY_MONITOR: 'Activity Monitor',
	DISK_STATUS: 'Disk Status',
	SYSTEM_NETWORK: 'System & Network'
}
