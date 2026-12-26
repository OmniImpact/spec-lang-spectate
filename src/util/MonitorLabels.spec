#! Package specLangSpectate:util
#! Shared display labels, metric names, and section titles across Spectate views and coordinators.

## Centralizes UI metric labels, chart titles, column headers, and action captions.
Class is MonitorLabels{
	replace [String] is namespace: ['specLangSpectate', 'util'];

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

	# Mini-monitor tabs & sections
	## Mini-monitor Status tab title.
	held String is TAB_STATUS: 'Status';
	## Mini-monitor Manage tab title.
	held String is TAB_MANAGE: 'Manage';
	## Mini-monitor details group box title.
	held String is DETAILS: 'Details';

	# Section titles
	## System & Network host details group box title.
	held String is HOST_DETAILS: 'Host Details';
	## System & Network interfaces group box title.
	held String is NETWORK_INTERFACES: 'Network Interfaces';
	## Disk Status unmatched block devices group box title.
	held String is OTHER_DEVICES: 'Other Devices';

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
	## Key label for Parent PID row.
	held String is KEY_PPID: 'Parent PID:';
	## Short key label for Parent PID on compact cards.
	held String is KEY_PARENT: 'Parent:';
	## Short key label for User on compact cards.
	held String is KEY_USER: 'User:';
	## Short key label for Group on compact cards.
	held String is KEY_GROUP: 'Group:';
	## Short key label for direct child count on compact cards.
	held String is KEY_CHILDREN: 'Children:';
	## Key label for User / Group row.
	held String is KEY_USER_GROUP: 'User / Group:';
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
