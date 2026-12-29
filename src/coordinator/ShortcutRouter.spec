#! Package specLangSpectate:coordinator
#! Unit-testable keyboard shortcut dispatcher mapping key intents to coordinator actions.

## Dispatches global Ctrl shortcuts and tab-scoped fallback keys using [MonitorTab].
Class is ShortcutRouter{
	replace [String] is namespace: ['specLangSpectate', 'coordinator'];

	merge [[String]] is using: [
		['base', 'suit', [KeyCode, KeyMod]],
		['specLangSpectate', 'coordinator', [ActivityCoordinator, ProcessCoordinator, ShellCoordinator]],
		['specLangSpectate', 'util', MonitorTab]
	];

	local ShellCoordinator is shell;
	local ProcessCoordinator is proc;
	local ActivityCoordinator is activity;

	## Initializes [ShortcutRouter] with the active tab coordinators.
	replace Function is init(ShellCoordinator is shell, ProcessCoordinator is proc, ActivityCoordinator is activity){
		:shell: shell;
		:proc: proc;
		:activity: activity;
	}

	## Handles global Ctrl+key shortcuts before widget dispatch. Returns `true` if handled.
	Function of Boolean is handleGlobal(Int is key, Int is mods){
		if { !KeyMod:hasCtrl(mods: mods) } then { return false; }
		if { key >= 49 && key <= 53 } then {
			shell:onTabChange(idx: key - 49);
			return true;
		}
		if { key == 100 || key == 68 } then {
			shell:toggleTheme();
			return true;
		}
		local MonitorTab is tab: shell:activeTab();
		if { tab == MonitorTab:PROCESS_TREE || tab == MonitorTab:PROCESS_GRID } then {
			if { key == 102 || key == 70 } then { proc:focusSearch(); return true; }
		}
		if { tab == MonitorTab:ACTIVITY_MONITOR } then {
			if { key == 98 || key == 66 } then { activity:toggleCoreBars(); return true; }
			if { key == 116 || key == 84 } then { activity:toggleCpuTemp(); return true; }
			if { key == 115 || key == 83 } then { activity:toggleSwap(); return true; }
			if { key == 119 || key == 87 } then { activity:toggleWindowPopover(); return true; }
		}
		return false;
	}

	## Handles context-sensitive fallback keys after widget dispatch. Returns `true` if handled.
	Function of Boolean is handleFallback(Int is key){
		local MonitorTab is tab: shell:activeTab();
		if { tab == MonitorTab:PROCESS_TREE || tab == MonitorTab:PROCESS_GRID } then {
			if { key == KeyCode:DELETE } then { proc:terminateSelected(); return true; }
			if { key == KeyCode:ESC } then { proc:cancelPendingAction(); return true; }
			return false;
		}
		if { tab == MonitorTab:ACTIVITY_MONITOR && key == KeyCode:ESC } then {
			activity:closeWindowPopover();
			return true;
		}
		return false;
	}
}
