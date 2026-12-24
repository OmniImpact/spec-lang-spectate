#! Package specLangSpectate
#! Composition root for spec-lang-spectate.

## Launches the spec-lang-spectate GUI window and timer-driven background samplers.
Class is Main{
	replace [String] is namespace: ['specLangSpectate'];

	replace [[String]] is using: [
		['base', 'cli', Cli],
		['base', 'fabric', ThemePreset],
		['base', 'signal', SignalBag],
		['base', 'struct', Map],
		['base', 'sys', [as Defer(), as Output(), as Time()]],
		['base', 'sys', 'thread', ThreadScope],
		['base', 'suit', [SuitApp, Theme]],
		['specLangSpectate', 'coordinator', [DiskCoordinator, ProcessCoordinator, ShellCoordinator]],
		['specLangSpectate', 'model', [DiskSnapshot, ProcessSnapshot]],
		['specLangSpectate', 'util', [AppConfigStore, MonitorIcons, SystemDiskProvider, SystemProcessProvider]],
		['specLangSpectate', 'view', AppView]
	];

	replace Function is init(Map of String is args){
		Cli():parseOrExit();
		local String is appIconSvg: MonitorIcons:load(path: MonitorIcons:APP_ICON);
		local SuitApp is app: (width: 600, height: 750, title: 'Spectate System Monitor', iconSvg: appIconSvg, centerOnOpen: true);
		local |Int| is activeTimerId: 0;
		local |Int| is currentRateMs: 1000;
		local >>ProcessSnapshot<< is snapQ: ();
		local >>DiskSnapshot<< is diskSnapQ: ();

		local ShellCoordinator is shell: (
			store: AppConfigStore(),
			onRefreshMsChanged: local Function(Int is nextMs){
				currentRateMs:set(value: nextMs);
			}
		);
		local ProcessCoordinator is procCoord: (processProvider: SystemProcessProvider());
		local DiskCoordinator is diskCoord: (diskProvider: SystemDiskProvider());
		currentRateMs:set(value: shell:refreshRateMs());

		local SignalBag is appBag: ();
		appBag:track(slot: 'theme', emitter: shell:themePreset(), collector: shell:themePreset():collect(
			onEmit: local Function(ThemePreset is preset){
				app:setTheme(theme: Theme:forPreset(preset: preset));
			}
		));
		app:setTheme(theme: Theme:forPreset(preset: shell:themePreset():current()));
		app:setRootView(view: AppView(shell: shell, proc: procCoord, disk: diskCoord));

		local |Int| is appliedRateMs: shell:refreshRateMs();
		ThreadScope:open(onError: local Function of Boolean(Any is err){
			Output:line(text: "[spectate] sampler error: {{err}}");
			return false;
		}, body: local Function(ThreadScope is scope){
			local SystemProcessProvider is procProv: ();
			local SystemDiskProvider is diskProv: ();
			local Function is startTimer: local Function(Int is ms){
				local Int is prevId: activeTimerId:get();
				if { prevId > 0 } then { Time:cancelTimer(timerId: prevId); }
				local Int is nextId: Time:setInterval(scope: scope, ms: ms, count: 0, callback: local Function(){
					snapQ:push(item: ProcessCoordinator:sampleSnapshot(provider: procProv));
					diskSnapQ:push(item: DiskCoordinator:sampleSnapshot(provider: diskProv));
					app:requestUiRedraw();
				});
				activeTimerId:set(value: nextId);
			};
			Defer:push(action: {
				local Int is tid: activeTimerId:get();
				if { tid > 0 } then {
					Time:cancelTimer(timerId: tid);
					activeTimerId:set(value: 0);
				}
				app:onBeforeRenderUi: local Function(Int is _w, Int is _h, Float is _scale){};
			});
			startTimer(ms: appliedRateMs:get());
			app:onBeforeRenderUi: local Function(Int is _w, Int is _h, Float is _scale){
				local Int is wantMs: currentRateMs:get();
				if { wantMs != appliedRateMs:get() } then {
					appliedRateMs:set(value: wantMs);
					startTimer(ms: wantMs);
				}
				local ProcessSnapshot is latest: ();
				local Boolean is gotOne: false;
				snapQ:drain(action: local Function(ProcessSnapshot is s){
					latest: s;
					gotOne: true;
				});
				if { gotOne } then {
					procCoord:applySnapshot(snap: latest);
				}
				local DiskSnapshot is latestDisk: ();
				local Boolean is gotDisk: false;
				diskSnapQ:drain(action: local Function(DiskSnapshot is d){
					latestDisk: d;
					gotDisk: true;
				});
				if { gotDisk } then {
					diskCoord:applySnapshot(snap: latestDisk);
				}
			};
			app:run();
		});
		appBag:clear();
	}
}
