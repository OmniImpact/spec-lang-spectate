#! Package specLangSpectate:coordinator
#! Reusable chart history time-window state implementing [IChartWindowCoordinator].

## Manages clamped duration (5..3600 s), popover visibility, and sample-cap computation.
Class of IChartWindowCoordinator is ChartWindowState{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'signal', [BoolEmitter, TextEmitter]],
		['specLangSpectate', 'coordinator', 'interfaces', IChartWindowCoordinator],
		['specLangSpectate', 'util', [FormatUtil, MetricMath]]
	];

	local Int is windowSec: 30;
	local Int is refreshMs: 1000;
	local Int is minCap: 5;
	local Int is maxCap: 300;
	local Function is onChanged: local Function(){};

	replace TextEmitter is windowLabel: (initial: '30s');
	replace TextEmitter is windowInput: (initial: '30');
	replace BoolEmitter is windowPopoverOpen: (initial: false);

	## Initializes a [ChartWindowState] with initial [windowSec], [refreshMs], bounds, and [onChanged] callback.
	replace Function is init(
		Int is windowSec: 30,
		Int is refreshMs: 1000,
		Int is minCap: 5,
		Int is maxCap: 300,
		Function is onChanged: local Function(){}
	){
		local Int is clamped: windowSec;
		if { clamped < 5 } then { clamped: 5; }
		if { clamped > 3600 } then { clamped: 3600; }
		:windowSec: clamped;
		:refreshMs: if({ refreshMs > 0 }, { refreshMs }, { 1000 });
		:minCap: minCap;
		:maxCap: maxCap;
		:onChanged: onChanged;
		windowLabel:emit(value: "{{clamped}}s");
		windowInput:emit(value: "{{clamped}}");
	}

	## Updates the refresh interval (ms) used to compute [sampleCap].
	Function is setRefreshMs(Int is ms){
		if { ms > 0 } then { refreshMs: ms; }
	}

	## Returns the active sample capacity for the configured window and refresh interval.
	Function of Int is sampleCap(){
		return MetricMath:sampleCap(windowSec: windowSec, refreshMs: refreshMs, minCap: minCap, maxCap: maxCap);
	}

	## Returns the current window duration in seconds.
	Function of Int is seconds(){ windowSec }

	replace Function is toggleWindowPopover(){
		local Boolean is next: !windowPopoverOpen:current();
		if { next } then { windowInput:emit(value: "{{windowSec}}"); }
		windowPopoverOpen:emit(value: next);
	}

	replace Function is closeWindowPopover(){ windowPopoverOpen:emit(value: false); }
	replace Function is onWindowInputChange(String is raw){ windowInput:emit(value: raw); }
	replace Function is applyPendingWindowSeconds(){ applyWindowSeconds(raw: windowInput:current()); }

	replace Function is applyWindowSeconds(String is raw){
		local Int is parsed: FormatUtil:parsePositiveInt(raw: raw);
		if { parsed > 0 } then {
			if { parsed < 5 } then { parsed: 5; }
			if { parsed > 3600 } then { parsed: 3600; }
			windowSec: parsed;
			windowLabel:emit(value: "{{parsed}}s");
			windowInput:emit(value: "{{parsed}}");
			local Function is cb: onChanged;
			cb();
		}
		windowPopoverOpen:emit(value: false);
	}
}
