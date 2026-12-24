#! Package specLangSpectate:util
#! Process visibility filter options for the Process Tree and Process Grid.

## Filter modes offered in the shared process summary bar dropdown.
Enum of String is ProcessFilter{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	USER_PROCESSES: 'User Processes',
	SYSTEM_PROCESSES: 'System Processes'
}
