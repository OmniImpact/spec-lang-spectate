#! Package specLangSpectate:model
#! Immutable display model for one selectable process card in the mini-monitor Manage tab.

## Immutable 3-line card payload representing one process in a single or group mini-monitor.
Class is MiniProcessCardRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	local Int is _pid: 0;
	local Boolean is _selected: false;
	local String is _title: '';
	local String is _line1: '';
	local String is _line2: '';
	local String is _line3: '';
	local Function is _onSelect: local Function(){};

	## Initializes an immutable [MiniProcessCardRow] with pre-bound [onSelect] intent.
	replace Function is init(
		Int is pid: 0,
		Boolean is selected: false,
		String is title: '',
		String is line1: '',
		String is line2: '',
		String is line3: '',
		Function is onSelect: local Function(){}
	){
		_pid: pid;
		_selected: selected;
		_title: title;
		_line1: line1;
		_line2: line2;
		_line3: line3;
		_onSelect: onSelect;
	}

	## Process ID represented by this card.
	Function of Int is pid(){ _pid }

	## Whether this card is currently selected.
	Function of Boolean is selected(){ _selected }

	## Card title line.
	Function of String is title(){ _title }

	## First detail line.
	Function of String is line1(){ _line1 }

	## Second detail line.
	Function of String is line2(){ _line2 }

	## Third (muted/wrapped) detail line.
	Function of String is line3(){ _line3 }

	## Pre-bound selection callback (avoids inline View closures).
	Function of Function is onSelect(){ _onSelect }
}
