#! Package specLangSpectate:model
#! Reactive display model for one selectable process card in the mini-monitor Manage tab.

## Stable 3-line card row whose field emitters update in place without rebuilding `ListColumn` widgets.
Class is MiniProcessCardRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, TextEmitter]]
	];

	local Int is _pid: 0;
	local Function is _onSelect: local Function(){};

	## Reactive selection flag for this card.
	BoolEmitter is selected: (initial: false);
	## Reactive card title line.
	TextEmitter is title: (initial: '');
	## Reactive first detail line.
	TextEmitter is line1: (initial: '');
	## Reactive second detail line.
	TextEmitter is line2: (initial: '');
	## Reactive third (muted/wrapped) detail line.
	TextEmitter is line3: (initial: '');

	## Initializes a [MiniProcessCardRow] with pre-bound [onSelect] intent.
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
		_onSelect: onSelect;
		:selected: (initial: selected);
		:title: (initial: title);
		:line1: (initial: line1);
		:line2: (initial: line2);
		:line3: (initial: line3);
	}

	## Updates reactive emitters in place, emitting only values that changed.
	Function is update(Boolean is selected, String is title, String is line1, String is line2, String is line3){
		if { :selected:current() != selected } then { :selected:emit(value: selected); }
		if { :title:current() != title } then { :title:emit(value: title); }
		if { :line1:current() != line1 } then { :line1:emit(value: line1); }
		if { :line2:current() != line2 } then { :line2:emit(value: line2); }
		if { :line3:current() != line3 } then { :line3:emit(value: line3); }
	}

	## Process ID represented by this card.
	Function of Int is pid(){ _pid }

	## Pre-bound selection callback (avoids inline View closures).
	Function of Function is onSelect(){ _onSelect }
}
