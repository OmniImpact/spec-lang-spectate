#! Package specLangSpectate
#! Composition root for spec-lang-spectate.

## Launches the spec-lang-spectate GUI window and timer-driven background sampler.
Class is Main{
	replace [String] is namespace: ['specLangSpectate'];

	replace [[String]] is using: [
		['base', 'cli', Cli],
		['base', 'signal', SignalBag],
		['base', 'struct', Map],
		['base', 'sys', [as Defer(), as Output(), as Time()]],
		['base', 'sys', 'thread', ThreadScope],
		['base', 'suit', [InputEvent, SuitApp, Theme]],
		['specLangSpectate', 'adapter', [ChartUiAdapter, MiniMonitorWindowAdapter, ProcessUiAdapter, ThemeMapper]],
		['specLangSpectate', 'coordinator', [
			ActivityCoordinator, DiskCoordinator, MiniMonitorManager,
			ProcessCoordinator, ShellCoordinator, ShortcutRouter, SystemNetworkCoordinator
		]],
		['specLangSpectate', 'model', [AppTheme, CoreCpuSnapshot, DiskSnapshot, NetworkSnapshot, ProcessSnapshot, SystemSampleBundle]],
		['base', 'sys', [GpuStats, MemoryStats]],
		['specLangSpectate', 'util', [
			AppConfigStore, IconCatalog, MonitorIcons, MonitorLabels, SystemClock,
			SystemCoreCpuReader, SystemCpuFreqProvider, SystemCpuTempProvider, SystemDiskProvider,
			SystemGpuProvider, SystemHardwareProvider, SystemMemoryProvider, SystemNetworkProvider,
			SystemProcessProvider
		]],
		['specLangSpectate', 'view', AppView]
	];

	local held Function is applyBundle(
		SystemSampleBundle is bundle,
		ProcessCoordinator is procCoord,
		DiskCoordinator is diskCoord,
		ActivityCoordinator is actCoord,
		SystemNetworkCoordinator is sysNetCoord,
		MiniMonitorManager is miniMgr
	){
		if { bundle:hasProcs() } then {
			procCoord:applySnapshot(snap: bundle:procs());
		}
		if { bundle:hasDisk() } then {
			diskCoord:applySnapshot(snap: bundle:disk());
		}
		if { bundle:hasActivity() } then {
			actCoord:applySnapshot(snap: bundle:coreCpu());
			actCoord:applyMemorySnapshot(snap: bundle:memory());
			actCoord:applyGpuSnapshot(snap: bundle:gpu());
			actCoord:applyCpuTempSnapshot(tempC: bundle:cpuTempC());
			actCoord:applyCpuFreqSnapshot(mhz: bundle:cpuFreqMhz());
		}
		if { bundle:hasNetwork() } then {
			sysNetCoord:applySnapshot(snap: bundle:network());
		}
		if { bundle:miniSnapshots():length() > 0 || bundle:hasActivity() || bundle:hasNetwork() } then {
			miniMgr:applySnapshots(snaps: bundle:miniSnapshots());
		}
	}

	local held Function is bindInputShortcuts(SuitApp is target, ShortcutRouter is router){
		local Function of Boolean(InputEvent) is dispatchFn: target:dispatchRootInput;
		local Function() is redrawFn: target:requestUiRedraw;
		local Function() is handledFn: target:markInputHandled;
		target:onInput: local Function(InputEvent is ev){
			local Boolean is handledGlobal: false;
			match ev when [
				InputEvent:Key: local Function(Int is key, Boolean is pressed, Int is mods){
					if { pressed && router:handleGlobal(key: key, mods: mods) } then {
						handledGlobal: true;
					}
				},
				else: local Function(){}
			]
			if { handledGlobal } then {
				handledFn();
				redrawFn();
				return;
			}
			if { !dispatchFn(ev) } then {
				local Boolean is handledFallback: false;
				match ev when [
					InputEvent:Key: local Function(Int is key, Boolean is pressed, Int is _mods){
						if { pressed && router:handleFallback(key: key) } then {
							handledFallback: true;
						}
					},
					else: local Function(){}
				]
				if { handledFallback } then {
					handledFn();
					redrawFn();
				}
			}
		};
	}

	local held Function is runSamplerLoop(
		SuitApp is app,
		>>SystemSampleBundle<< is bundleQ,
		ShellCoordinator is shell,
		ProcessCoordinator is procCoord,
		DiskCoordinator is diskCoord,
		ActivityCoordinator is actCoord,
		SystemNetworkCoordinator is sysNetCoord,
		MiniMonitorManager is miniMgr
	){
		local |Int| is activeTimerId: 0;
		local |Int| is appliedRateMs: shell:refreshRateMs();
		local |Int| is activeTabAtomic: shell:selectedTab:current();
		ThreadScope:open(onError: local Function of Boolean(Any is err){
			Output:line(text: "[spectate] sampler error: {{err}}");
			return false;
		}, body: local Function(ThreadScope is scope){
			local SystemClock is wClock: ();
			local SystemProcessProvider is procProv: ();
			local SystemDiskProvider is diskProv: ();
			local SystemCoreCpuReader is cpuProv: ();
			local SystemMemoryProvider is memProv: ();
			local SystemGpuProvider is gpuProv: ();
			local SystemCpuTempProvider is tempProv: ();
			local SystemCpuFreqProvider is freqProv: ();
			local SystemNetworkProvider is netProv: ();
			local Function is startTimer: local Function(Int is ms){
				local Int is prevId: activeTimerId:get();
				if { prevId > 0 } then { Time:cancelTimer(timerId: prevId); }
				local Int is nextId: Time:setInterval(scope: scope, ms: ms, count: 0, callback: local Function(){
					local Int is tabIdx: activeTabAtomic:get();
					local Boolean is hasProcMini: miniMgr:hasOpenProcessMonitors();
					local Boolean is hasNetMini: miniMgr:hasOpenNetMonitors();
					local Boolean is wantProcs: tabIdx == 0 || tabIdx == 1;
					local Boolean is wantActivity: tabIdx == 2 || hasProcMini;
					local Boolean is wantDisk: tabIdx == 3;
					local Boolean is wantNetwork: tabIdx == 4 || hasProcMini || hasNetMini;

					local ProcessSnapshot is procsSnap: if({ wantProcs }, { ProcessCoordinator:sampleSnapshot(provider: procProv, clock: wClock) }, { ProcessSnapshot() });
					local DiskSnapshot is diskSnap: if({ wantDisk }, { DiskCoordinator:sampleSnapshot(provider: diskProv, clock: wClock) }, { DiskSnapshot() });
					local CoreCpuSnapshot is cpuSnap: if({ wantActivity }, { cpuProv:sample() }, { CoreCpuSnapshot() });
					local MemoryStats is memSnap: if({ wantActivity }, { memProv:sample() }, { MemoryStats() });
					local GpuStats is gpuSnap: if({ wantActivity }, { gpuProv:sample() }, { GpuStats() });
					local Float is tempVal: if({ wantActivity }, { tempProv:sampleC() }, { -1.0 });
					local Int is freqVal: if({ wantActivity }, { freqProv:sampleMhz() }, { -1 });
					local NetworkSnapshot is netSnap: if(
						{ wantNetwork },
						{ SystemNetworkCoordinator:sampleSnapshot(provider: netProv, clock: wClock) },
						{ NetworkSnapshot() }
					);

					bundleQ:push(item: SystemSampleBundle(
						procs: procsSnap,
						disk: diskSnap,
						coreCpu: cpuSnap,
						memory: memSnap,
						gpu: gpuSnap,
						cpuTempC: tempVal,
						cpuFreqMhz: freqVal,
						network: netSnap,
						miniSnapshots: if({ hasProcMini }, { miniMgr:sampleOpen(workerProvider: procProv, workerClock: wClock) }, { [] }),
						hasProcs: wantProcs,
						hasDisk: wantDisk,
						hasActivity: wantActivity,
						hasNetwork: wantNetwork
					));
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
				app:onInput: local Function(InputEvent is _ev){};
			});
			startTimer(ms: appliedRateMs:get());
			app:onBeforeRenderUi: local Function(Int is _w, Int is _h, Float is _scale){
				local Int is curTab: shell:selectedTab:current();
				if { curTab != activeTabAtomic:get() } then {
					activeTabAtomic:set(value: curTab);
				}
				local Int is wantMs: shell:refreshRateMs();
				if { wantMs != appliedRateMs:get() } then {
					appliedRateMs:set(value: wantMs);
					startTimer(ms: wantMs);
				}
				local SystemSampleBundle is latest: ();
				local Boolean is got: false;
				bundleQ:drain(action: local Function(SystemSampleBundle is b){ latest: b; got: true; });
				if { got } then {
					Main:applyBundle(
						bundle: latest,
						procCoord: procCoord,
						diskCoord: diskCoord,
						actCoord: actCoord,
						sysNetCoord: sysNetCoord,
						miniMgr: miniMgr
					);
				}
			};
			app:run();
		});
	}

	## Initializes the application composition root, binds coordinators and View adapters, and runs the UI loop.
	##
	## @param args: Command-line arguments map passed by the Spec runtime.
	replace Function is init(Map of String is args){
		Cli():parseOrExit();
		local IconCatalog is icons: ();
		local SuitApp is app: (
			width: 600,
			height: 750,
			title: MonitorLabels:APP_TITLE,
			iconSvg: icons:icon(path: MonitorIcons:APP_ICON),
			centerOnOpen: true
		);
		local SystemClock is clock: ();
		local SystemHardwareProvider is hwProv: ();
		local AppConfigStore is store: ();
		local ShellCoordinator is shell: (store: store, icons: icons);
		local Int is initialRateMs: shell:refreshRateMs();
		local SystemProcessProvider is mainProcProv: ();

		local ActivityCoordinator is actCoord: (
			coreCpuProvider: SystemCoreCpuReader(),
			memoryProvider: SystemMemoryProvider(),
			gpuProvider: SystemGpuProvider(),
			cpuTempProvider: SystemCpuTempProvider(),
			cpuFreqProvider: SystemCpuFreqProvider(),
			settingsStore: store,
			hardwareProvider: hwProv,
			icons: icons,
			refreshMs: initialRateMs
		);
		local SystemNetworkCoordinator is sysNetCoord: (
			provider: SystemNetworkProvider(),
			hardwareProvider: hwProv,
			clock: clock,
			refreshMs: initialRateMs
		);
		local MiniMonitorWindowAdapter is winAdapter: (app: app);
		local MiniMonitorManager is miniMgr: (
			procProvider: mainProcProv,
			clock: clock,
			icons: icons,
			settingsStore: store,
			windowPort: winAdapter,
			actCoord: actCoord,
			sysNetCoord: sysNetCoord,
			initialRateMs: initialRateMs
		);
		winAdapter:setOnClosed(handler: miniMgr:unregister);
		sysNetCoord:setNavigator(nav: miniMgr);
		shell:addRefreshListener(listener: actCoord);
		shell:addRefreshListener(listener: sysNetCoord);
		shell:addRefreshListener(listener: miniMgr);

		local ProcessCoordinator is procCoord: (
			processProvider: mainProcProv,
			clock: clock,
			icons: icons,
			navigator: miniMgr
		);
		local DiskCoordinator is diskCoord: (diskProvider: SystemDiskProvider(), clock: clock);

		local ProcessUiAdapter is procUi: (proc: procCoord);
		local ChartUiAdapter is charts: ();
		local SignalBag is appBag: ();
		Defer:push(action: {
			appBag:clear();
			procUi:dispose();
			charts:dispose();
			winAdapter:disposeAll();
		});
		appBag:track(slot: 'theme', emitter: shell:theme, collector: shell:theme:collect(
			onEmit: local Function(AppTheme is t){
				app:setTheme(theme: Theme:forPreset(preset: ThemeMapper:toPreset(theme: t)));
			}
		));
		app:setTheme(theme: Theme:forPreset(preset: ThemeMapper:toPreset(theme: shell:theme:current())));
		app:setRootView(view: AppView(
			shell: shell, proc: procCoord, procUi: procUi,
			disk: diskCoord, activity: actCoord, sysNet: sysNetCoord, charts: charts
		));
		Main:bindInputShortcuts(target: app, router: ShortcutRouter(shell: shell, proc: procCoord, activity: actCoord));

		local >>SystemSampleBundle<< is bundleQ: ();
		Main:runSamplerLoop(
			app: app, bundleQ: bundleQ, shell: shell,
			procCoord: procCoord, diskCoord: diskCoord,
			actCoord: actCoord, sysNetCoord: sysNetCoord, miniMgr: miniMgr
		);
	}
}
