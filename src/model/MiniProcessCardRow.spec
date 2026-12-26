#! Package specLangSpectate:model
#! Display model for one selectable process card in the mini-monitor Manage tab.

## Immutable 3-line card payload representing one process in a single or group mini-monitor.
Class is MiniProcessCardRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	Int is pid: 0;
	Boolean is selected: false;
	String is title: '';
	String is line1: '';
	String is line2: '';
	String is line3: '';
}
