#! Package specLangSpectate
#! Composition root for spec-lang-spectate.

## Launches the spec-lang-spectate GUI window and timer-driven process sampler.
Class is Main{
	replace [String] is namespace: ['specLangSpectate'];

	replace [[String]] is using: [
		['base', 'cli', Cli],
		['base', 'fabric', ThemePreset],
		['base', 'signal', SignalBag],
		['base', 'struct', Map],
		['base', 'sys', [as Defer(), as Time()]],
		['base', 'sys', 'thread', ThreadScope],
		['base', 'suit', [SuitApp, Theme]],
		['specLangSpectate', 'coordinator', AppCoordinator],
		['specLangSpectate', 'model', ProcessSnapshot],
		['specLangSpectate', 'util', [AppConfigStore, MonitorIcons, SystemProcessProvider]],
		['specLangSpectate', 'view', AppView]
	];

	replace Function is init(Map of String is args){
		Cli():parseOrExit();
		local String is appIconSvg: MonitorIcons:load(path: MonitorIcons:APP_ICON);
		local SuitApp is app: (width: 600, height: 750, title: 'Spectate System Monitor', iconSvg: appIconSvg, centerOnOpen: true);
		local |Int| is activeTimerId: 0;
		local |Int| is currentRateMs: 1000;
		local >>ProcessSnapshot<< is snapQ: ();
		local >>SuitApp<< is appQ: ();
		appQ:push(item: app);

		local AppCoordinator is coord: (
			store: AppConfigStore(),
			processProvider: SystemProcessProvider(),
			sunIconSvg: MonitorIcons:load(path: MonitorIcons:SUN),
			moonIconSvg: MonitorIcons:load(path: MonitorIcons:MOON),
			aboutIconSvg: MonitorIcons:load(path: MonitorIcons:ABOUT),
			refreshIconSvg: MonitorIcons:load(path: MonitorIcons:REFRESH_CLOCK),
			pauseIconSvg: MonitorIcons:load(path: MonitorIcons:PAUSE),
			resumeIconSvg: MonitorIcons:load(path: MonitorIcons:RESUME),
			stopIconSvg: MonitorIcons:load(path: MonitorIcons:STOP),
			killIconSvg: MonitorIcons:load(path: MonitorIcons:KILL),
			interruptIconSvg: MonitorIcons:load(path: MonitorIcons:INTERRUPT),
			reloadIconSvg: MonitorIcons:load(path: MonitorIcons:RELOAD),
			onRefreshMsChanged: local Function(Int is nextMs){
				currentRateMs:set(value: nextMs);
			}
		);
		currentRateMs:set(value: coord:refreshRateMs());

		local SignalBag is appBag: ();
		appBag:track(slot: 'theme', emitter: coord:themePreset(), collector: coord:themePreset():collect(
			onEmit: local Function(ThemePreset is preset){
				app:setTheme(theme: Theme:forPreset(preset: preset));
			}
		));
		app:setTheme(theme: Theme:forPreset(preset: coord:themePreset():current()));
		app:setRootView(view: AppView(coord: coord));

		local |Int| is appliedRateMs: coord:refreshRateMs();
		ThreadScope:open(onError: local Function of Boolean(Any is _e){ return false; }, body: local Function(ThreadScope is scope){
			local SuitApp is uiApp: appQ:pop(default: SuitApp());
			local SystemProcessProvider is provider: ();
			local Function is startTimer: local Function(Int is ms){
				local Int is prevId: activeTimerId:get();
				if { prevId > 0 } then { Time:cancelTimer(timerId: prevId); }
				local Int is nextId: Time:setInterval(scope: scope, ms: ms, count: 0, callback: local Function(){
					snapQ:push(item: AppCoordinator:sampleSnapshot(provider: provider));
					uiApp:requestUiRedraw();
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
					coord:applySnapshot(snap: latest);
				}
			};
			app:run();
		});
		appBag:clear();
	}
}
