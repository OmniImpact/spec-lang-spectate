#! Package specLangSpectate:util
#! Shared display labels, tooltips, units, metric names, and section titles across Spectate.

## Centralizes UI metric labels, chart titles, column headers, tooltips, and action captions.
Class is MonitorLabels{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	# App metadata
	## Application window title.
	held String is APP_TITLE: 'Spectate System Monitor';

	# Units & placeholders
	## Percent suffix.
	held String is UNIT_PCT: '%';
	## Gigabytes axis/tooltip suffix.
	held String is UNIT_GB: ' GB';
	## Megabytes per second suffix.
	held String is UNIT_MB_S: ' MB/s';
	## Short seconds suffix.
	held String is UNIT_SEC_SHORT: 's';
	## Default chart window placeholder text.
	held String is WINDOW_PLACEHOLDER: '30';

	# Metric & chart titles
	## Short CPU metric label.
	held String is CPU: 'CPU';
	## Full CPU usage chart title.
	held String is CPU_USAGE: 'CPU Usage';
	## Short memory metric label.
	held String is MEM: 'Mem';
	## Full memory metric label.
	held String is MEMORY: 'Memory';
	## I/O metric label.
	held String is IO: 'I/O';
	## Mini-monitor I/O chart title with unit.
	held String is IO_RATE: 'I/O (MB/s)';
	## Short GPU metric label.
	held String is GPU: 'GPU';
	## Full GPU usage chart title.
	held String is GPU_USAGE: 'GPU Usage';
	## Short GPU memory metric label.
	held String is GPU_MEM: 'GPU Mem';
	## Full GPU memory chart title.
	held String is GPU_MEMORY: 'GPU Memory';
	## Fallback mini-monitor title when per-process GPU is unavailable.
	held String is GPU_TOTAL: 'GPU (Total)';
	## Fallback mini-monitor title for system GPU memory.
	held String is GPU_MEM_TOTAL: 'GPU Mem (GB) (Total)';
	## Short video memory series label.
	held String is VRAM: 'VRAM';
	## Short network metric label.
	held String is NET: 'Net';
	## Fallback mini-monitor title for system network throughput.
	held String is NET_RATE_TOTAL: 'Net (MB/s) (Total)';
	## Full network metric label.
	held String is NETWORK: 'Network';
	## Read I/O series label.
	held String is READ: 'Read';
	## Write I/O series label.
	held String is WRITE: 'Write';
	## Used memory series label.
	held String is USED: 'Used';
	## Buffer memory series label.
	held String is BUFFERS: 'Buffers';
	## Cached memory series label.
	held String is CACHED: 'Cached';
	## Swap gauge bottom label.
	held String is SWAP: 'Swap';
	## Network receive series/legend label.
	held String is RX: 'RX';
	## Network transmit series/legend label.
	held String is TX: 'TX';
	## Fallback label for the CPU temperature gauge when frequency is unavailable.
	held String is TEMPERATURE: 'Temperature';
	## High-threshold annotation label on the per-core bar chart.
	held String is HIGH: 'High';

	# Mini-monitor tabs
	## Mini-monitor Status tab title.
	held String is TAB_STATUS: 'Status';
	## Mini-monitor Manage tab title.
	held String is TAB_MANAGE: 'Manage';

	# Section titles
	## System & Network host details group box title.
	held String is HOST_DETAILS: 'Host Details';
	## System & Network interfaces group box title.
	held String is NETWORK_INTERFACES: 'Network Interfaces';
	## Disk Status unmatched block devices group box title.
	held String is OTHER_DEVICES: 'Other Devices';
	## Disk Status unmounted partitions group box title.
	held String is UNMOUNTED_PARTITIONS: 'Unmounted Partitions';
	## Network interface mini-monitor details group box title.
	held String is INTERFACE_DETAILS: 'Interface Details';

	# Key-value labels
	## PID label.
	held String is PID: 'PID';
	## Parent PID label.
	held String is PPID: 'PPID';
	## Process column/label.
	held String is PROCESS: 'Process';
	## Name column label.
	held String is NAME: 'Name';
	## User column label.
	held String is USER: 'User';
	## Group column label.
	held String is GROUP: 'Group';
	## Key label for PID row.
	held String is KEY_PID: 'PID:';
	## Short key label for Parent PID on compact cards.
	held String is KEY_PARENT: 'Parent:';
	## Short key label for User on compact cards.
	held String is KEY_USER: 'User:';
	## Short key label for Group on compact cards.
	held String is KEY_GROUP: 'Group:';
	## Short key label for direct child count on compact cards.
	held String is KEY_CHILDREN: 'Children:';
	## Key label for Handles row.
	held String is KEY_HANDLES: 'Handles:';
	## Key label for Priority row.
	held String is KEY_PRIORITY: 'Priority:';
	## Key label for executable Path row.
	held String is KEY_PATH: 'Path:';
	## Key label for Host row.
	held String is KEY_HOST: 'Host:';
	## Key label for OS row.
	held String is KEY_OS: 'OS:';
	## Key label for Kernel row.
	held String is KEY_KERNEL: 'Kernel:';
	## Key label for Arch row.
	held String is KEY_ARCH: 'Arch:';
	## Key label for CPU row.
	held String is KEY_CPU: 'CPU:';
	## Key label for GPU row.
	held String is KEY_GPU: 'GPU:';
	## Key label for Uptime row.
	held String is KEY_UPTIME: 'Uptime:';
	## Key label for Load row.
	held String is KEY_LOAD: 'Load:';
	## Key label for interface link status.
	held String is KEY_STATUS: 'Status:';
	## Key label for interface link speed.
	held String is KEY_SPEED: 'Speed:';
	## Key label for interface MAC address.
	held String is KEY_MAC: 'MAC:';
	## Key label for interface IPv4 address.
	held String is KEY_IPV4: 'IPv4:';
	## Key label for interface IPv6 address.
	held String is KEY_IPV6: 'IPv6:';
	## Key label for interface cumulative byte totals.
	held String is KEY_TOTALS: 'Totals:';
	## Key label for interface packet counts.
	held String is KEY_PACKETS: 'Packets:';
	## Key label for interface error/drop counts.
	held String is KEY_ERR_DROP: 'Err/Drop:';

	# Tooltips
	## Tooltip for toggling per-core bar chart.
	held String is TIP_CORE_BARS: 'Toggle per-core bar chart';
	## Tooltip for toggling CPU and GPU temperature/speed gauges.
	held String is TIP_CPU_TEMP: 'Toggle temperature & speed gauges';
	## Tooltip for toggling Swap usage gauge.
	held String is TIP_SWAP: 'Toggle Swap usage gauge';
	## Tooltip for chart history input.
	held String is TIP_WINDOW_INPUT: 'Seconds to track (5–3600)';
	## Tooltip for temperature unit toggle.
	held String is TIP_TEMP_UNIT: 'Click to toggle °C / °F';
	## Tooltip for chart history button.
	held String is TIP_WINDOW_BTN: 'Set chart history window (seconds)';
	## Tooltip for mini-monitor opacity button.
	held String is TIP_OPACITY: 'Adjust window opacity';
	## Tooltip for mini-monitor pin button.
	held String is TIP_PIN: 'Pin borderless on top & lock';
	## Tooltip for mini-monitor opacity slider.
	held String is TIP_OPACITY_SLIDER: 'Window opacity (%)';
	## Tooltip for process filter dropdown.
	held String is TIP_PROC_FILTER: 'Filter displayed processes';
	## Tooltip for process search input.
	held String is TIP_PROC_SEARCH: 'Filter processes by name, PID, or user (fuzzy)';
	## Tooltip for theme toggle button.
	held String is TIP_THEME: 'Toggle Light / Dark theme';
	## Tooltip for About button.
	held String is TIP_ABOUT: 'About Spectate System Monitor';
	## Tooltip for refresh rate dropdown.
	held String is TIP_REFRESH_RATE: 'Monitor refresh rate';
	## Tooltip for clickable network interface link.
	held String is TIP_IFACE_OPEN: 'Open interface monitor';

	# Controls, actions & status labels
	## Pause action button label.
	held String is PAUSE: 'Pause';
	## Resume action button label.
	held String is RESUME: 'Resume';
	## Interrupt action button label.
	held String is INTERRUPT: 'Interrupt';
	## Reload action button label.
	held String is RELOAD: 'Reload';
	## Terminate action button label.
	held String is TERMINATE: 'Terminate';
	## Kill action button label.
	held String is KILL: 'Kill';
	## Confirmation button default label.
	held String is CONFIRM: 'Confirm';
	## Cancel button label.
	held String is CANCEL: 'Cancel';
	## Popover apply button label.
	held String is SET: 'Set';
	## About button label.
	held String is ABOUT: 'About';
	## Process search input placeholder.
	held String is FILTER_PLACEHOLDER: 'Filter...';
	## Light theme label.
	held String is LIGHT: 'Light';
	## Dark theme label.
	held String is DARK: 'Dark';
	## Fallback value when a host field is unknown.
	held String is UNKNOWN: 'Unknown';
	## Fallback value when no GPU is detected.
	held String is NONE_DETECTED: 'None detected';
	## Network interface up state label.
	held String is UP: 'Up';
	## Network interface down state label.
	held String is DOWN: 'Down';
}
