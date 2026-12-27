#! Package specLangSpectate:model
#! Immutable process grid row DTO decoupled from `base:wardrobe:TableRow`.

## Pure row payload emitted by [IProcessCoordinator] and mapped to `TableRow` in the View layer.
Class is ProcessGridRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['specLangSpectate', 'util', CpuLoadLevel]
	];

	local String is _key: '';
	local [String] is _cells: [];
	local [Float] is _sortValues: [];
	local CpuLoadLevel is _loadLevel: CpuLoadLevel:IDLE;
	local Boolean is _canActivate: true;
	local String is _badgeText: '';
	local Boolean is _badgeClickable: false;

	## Initializes an immutable [ProcessGridRow].
	replace Function is init(
		String is key: '',
		[String] is cells: [],
		[Float] is sortValues: [],
		CpuLoadLevel is loadLevel: CpuLoadLevel:IDLE,
		Boolean is canActivate: true,
		String is badgeText: '',
		Boolean is badgeClickable: false
	){
		_key: key;
		_cells: cells;
		_sortValues: sortValues;
		_loadLevel: loadLevel;
		_canActivate: canActivate;
		_badgeText: badgeText;
		_badgeClickable: badgeClickable;
	}

	## Stable row identifier (PID string).
	Function of String is key(){ _key }

	## Formatted display cell values.
	Function of [String] is cells(){ _cells }

	## Numeric sort keys parallel to [cells].
	Function of [Float] is sortValues(){ _sortValues }

	## Semantic CPU utilization band mapped to row tint in the View layer.
	Function of CpuLoadLevel is loadLevel(){ _loadLevel }

	## Whether the row can be opened in a mini-monitor.
	Function of Boolean is canActivate(){ _canActivate }

	## Optional numeric descendant badge text.
	Function of String is badgeText(){ _badgeText }

	## Whether the descendant badge can be clicked to open a group monitor.
	Function of Boolean is badgeClickable(){ _badgeClickable }
}
