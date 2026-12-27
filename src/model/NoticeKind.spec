#! Package specLangSpectate:model
#! Semantic notification severity decoupled from UI toast kinds.

## Severity level for confirmation and feedback overlays.
Enum is NoticeKind{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	INFO,
	WARNING,
	ERROR
}
