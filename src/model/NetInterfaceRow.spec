#! Package specLangSpectate:model
#! Reactive display row model for a network interface card on the System & Network tab.

## Stable row object whose field emitters update in place without rebuilding `ListColumn` widgets.
Class is NetInterfaceRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'signal', TextEmitter]
	];

	local String is _name: '';
	local Function is _onSelect: local Function(){};

	## Reactive link state and speed text.
	TextEmitter is statusText: (initial: '');
	## Reactive live RX/TX throughput string.
	TextEmitter is ratesText: (initial: '');
	## Reactive cumulative RX/TX totals string.
	TextEmitter is totalsText: (initial: '');

	## Initializes a [NetInterfaceRow] with initial values and pre-bound [onSelect] callback.
	replace Function is init(
		String is name: '',
		String is statusText: '',
		String is ratesText: '',
		String is totalsText: '',
		Function is onSelect: local Function(){}
	){
		_name: name;
		_onSelect: onSelect;
		:statusText: (initial: statusText);
		:ratesText: (initial: ratesText);
		:totalsText: (initial: totalsText);
	}

	## Updates reactive text emitters in place, emitting only values that changed.
	Function is update(String is statusText, String is ratesText, String is totalsText){
		if { :statusText:current() != statusText } then { :statusText:emit(value: statusText); }
		if { :ratesText:current() != ratesText } then { :ratesText:emit(value: ratesText); }
		if { :totalsText:current() != totalsText } then { :totalsText:emit(value: totalsText); }
	}

	## Interface name (e.g. `'enp5s0'`, `'wlan0'`).
	Function of String is name(){ _name }

	## Pre-bound callback opening a mini-monitor for this interface.
	Function of Function is onSelect(){ _onSelect }
}
