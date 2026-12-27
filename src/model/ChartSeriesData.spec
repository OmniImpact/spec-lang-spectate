#! Package specLangSpectate:model
#! Immutable UI-agnostic chart series data record.

## Carries one named numeric series and its semantic [ChartSeriesRole].
Class is ChartSeriesData{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['specLangSpectate', 'model', ChartSeriesRole]
	];

	local String is _name: '';
	local [Float] is _values: [];
	local ChartSeriesRole is _role: ChartSeriesRole:CPU_CORE;

	## Initializes an immutable [ChartSeriesData] record.
	replace Function is init(
		String is name: '',
		[Float] is values: [],
		ChartSeriesRole is role: ChartSeriesRole:CPU_CORE
	){
		_name: name;
		_values: values;
		_role: role;
	}

	## Series display name.
	Function of String is name(){ _name }

	## Ordered numeric sample values.
	Function of [Float] is values(){ _values }

	## Semantic styling role mapped to colors/strokes in the View layer.
	Function of ChartSeriesRole is role(){ _role }
}
