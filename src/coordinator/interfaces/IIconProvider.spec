#! Package specLangSpectate:coordinator:interfaces
#! Outbound icon asset port isolating coordinators from filesystem/bundle I/O.

## Resolves SVG icon markup by asset path or process control action.
Interface is IIconProvider{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'sys', ProcessAction]
	];

	## Returns the SVG markup for logical asset [path], or `''` if unavailable.
	Function of String is icon(String is path);

	## Returns the SVG markup for process control [action], or `''` if unavailable.
	Function of String is forProcessAction(ProcessAction is action);
}
