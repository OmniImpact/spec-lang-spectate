#! Package specLangSpectate:model
#! Immutable display payload for a network interface row on the System & Network tab.

## Immutable view payload emitted for each active network interface.
Class is NetInterfaceRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	local String is _name: '';
	local String is _statusText: '';
	local String is _ratesText: '';
	local String is _totalsText: '';

	## Initializes an immutable [NetInterfaceRow].
	replace Function is init(
		String is name: '',
		String is statusText: '',
		String is ratesText: '',
		String is totalsText: ''
	){
		_name: name;
		_statusText: statusText;
		_ratesText: ratesText;
		_totalsText: totalsText;
	}

	## Interface name (e.g. `'enp5s0'`, `'wlan0'`).
	Function of String is name(){ _name }

	## Formatted link state and speed.
	Function of String is statusText(){ _statusText }

	## Formatted live RX/TX throughput string.
	Function of String is ratesText(){ _ratesText }

	## Formatted cumulative RX/TX totals string.
	Function of String is totalsText(){ _totalsText }
}
