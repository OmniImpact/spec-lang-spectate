#! Package specLangSpectate:util
#! Semantic CPU load bands decoupled from widget tint integers.

## CPU utilization level for a process row.
Enum is CpuLoadLevel{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	IDLE,
	LOW,
	MODERATE,
	HIGH
}
