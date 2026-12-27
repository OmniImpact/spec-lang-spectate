#! Package specLangSpectate:model
#! Immutable process tree row DTO decoupled from `base:wardrobe:TreeNode`.

## Pure hierarchy payload emitted by [IProcessCoordinator] and adapted in the View layer.
Class is ProcessTreeRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	local String is _id: '';
	local String is _label: '';
	local [String] is _columns: [];
	local Boolean is _expandable: false;
	local Boolean is _expanded: true;
	local Boolean is _canActivate: true;
	local String is _badgeText: '';
	local Boolean is _badgeClickable: false;
	local [ProcessTreeRow] is _children: [];

	## Initializes an immutable [ProcessTreeRow].
	replace Function is init(
		String is id: '',
		String is label: '',
		[String] is columns: [],
		Boolean is expandable: false,
		Boolean is expanded: true,
		Boolean is canActivate: true,
		String is badgeText: '',
		Boolean is badgeClickable: false,
		[ProcessTreeRow] is children: []
	){
		_id: id;
		_label: label;
		_columns: columns;
		_expandable: expandable;
		_expanded: expanded;
		_canActivate: canActivate;
		_badgeText: badgeText;
		_badgeClickable: badgeClickable;
		_children: children;
	}

	## Stable node identifier (PID string).
	Function of String is id(){ _id }

	## Primary display label (process name).
	Function of String is label(){ _label }

	## Trailing column cell values (`[user, group, pid]`).
	Function of [String] is columns(){ _columns }

	## Whether the node has child processes to expand.
	Function of Boolean is expandable(){ _expandable }

	## Whether the node is currently expanded.
	Function of Boolean is expanded(){ _expanded }

	## Whether the node can be opened in a mini-monitor.
	Function of Boolean is canActivate(){ _canActivate }

	## Optional numeric descendant badge text.
	Function of String is badgeText(){ _badgeText }

	## Whether the descendant badge can be clicked to open a group monitor.
	Function of Boolean is badgeClickable(){ _badgeClickable }

	## Immutable list of child [ProcessTreeRow] entries.
	Function of [ProcessTreeRow] is children(){ _children }
}
