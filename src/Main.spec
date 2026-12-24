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
		['base', 'sys', [as Defer(), GpuStats, MemoryStats, as Output(), SystemStats, as Time()]],
		['base', 'sys', 'thread', ThreadScope],
		['base', 'suit', [SuitApp, Theme]],
		['specLangSpectate', 'coordinator', [ActivityCoordinator, DiskCoordinator, ProcessCoordinator, ShellCoordinator]],
		['specLangSpectate', 'model', [CoreCpuSnapshot, DiskSnapshot, ProcessSnapshot]],
		['specLangSpectate', 'util', [
			AppConfigStore, MonitorIcons, SystemCoreCpuReader, SystemCpuTempProvider,
			SystemDiskProvider, SystemGpuProvider, SystemMemoryProvider, SystemProcessProvider
		]],
		['specLangSpectate', 'view', AppView]
	];

	local Function is drainQueues(
		>>ProcessSnapshot<< is snapQ,
		>>DiskSnapshot<< is diskSnapQ,
		>>CoreCpuSnapshot<< is coreSnapQ,
		>>MemoryStats<< is memSnapQ,
		>>GpuStats<< is gpuSnapQ,
		>>Float<< is tempSnapQ,
		ProcessCoordinator is procCoord,
		DiskCoordinator is diskCoord,
		ActivityCoordinator is actCoord
	){
		local ProcessSnapshot is latest: ();
		local Boolean is gotOne: false;
		snapQ:drain(action: local Function(ProcessSnapshot is s){ latest: s; gotOne: true; });
		if { gotOne } then { procCoord:applySnapshot(snap: latest); }
		local DiskSnapshot is latestDisk: ();
		local Boolean is gotDisk: false;
		diskSnapQ:drain(action: local Function(DiskSnapshot is d){ latestDisk: d; gotDisk: true; });
		if { gotDisk } then { diskCoord:applySnapshot(snap: latestDisk); }
		local CoreCpuSnapshot is latestCore: ();
		local Boolean is gotCore: false;
		coreSnapQ:drain(action: local Function(CoreCpuSnapshot is c){ latestCore: c; gotCore: true; });
		if { gotCore } then { actCoord:applySnapshot(snap: latestCore); }
		local MemoryStats is latestMem: ();
		local Boolean is gotMem: false;
		memSnapQ:drain(action: local Function(MemoryStats is m){ latestMem: m; gotMem: true; });
		if { gotMem } then { actCoord:applyMemorySnapshot(snap: latestMem); }
		local GpuStats is latestGpu: ();
		local Boolean is gotGpu: false;
		gpuSnapQ:drain(action: local Function(GpuStats is g){ latestGpu: g; gotGpu: true; });
		if { gotGpu } then { actCoord:applyGpuSnapshot(snap: latestGpu); }
		local Float is latestTemp: -1.0;
		local Boolean is gotTemp: false;
		tempSnapQ:drain(action: local Function(Float is tc){ latestTemp: tc; gotTemp: true; });
		if { gotTemp } then { actCoord:applyCpuTempSnapshot(tempC: latestTemp); }
	}

	## Initializes the application composition root, binds coordinators to [AppView], and runs the UI loop.
	##
	## @param args: Command-line arguments map passed by the Spec runtime.
	replace Function is init(Map of String is args){
		Cli():parseOrExit();
		local String is appIconSvg: MonitorIcons:load(path: MonitorIcons:APP_ICON);
		local SuitApp is app: (width: 600, height: 750, title: 'Spectate System Monitor', iconSvg: appIconSvg, centerOnOpen: true);
		local |Int| is activeTimerId: 0;
		local |Int| is currentRateMs: 1000;
		local >>ProcessSnapshot<< is snapQ: ();
		local >>DiskSnapshot<< is diskSnapQ: ();
		local >>CoreCpuSnapshot<< is coreSnapQ: ();
		local >>MemoryStats<< is memSnapQ: ();
		local >>GpuStats<< is gpuSnapQ: ();
		local >>Float<< is tempSnapQ: ();

		local AppConfigStore is store: ();
		local Int is initialRateMs: store:loadRefreshRateMs();
		local ActivityCoordinator is actCoord: (
			coreCpuProvider: SystemCoreCpuReader(),
			memoryProvider: SystemMemoryProvider(),
			gpuProvider: SystemGpuProvider(),
			cpuTempProvider: SystemCpuTempProvider(),
			settingsStore: store,
			hardwareInfo: SystemStats():hardwareInfo(),
			refreshMs: initialRateMs
		);
		local ShellCoordinator is shell: (
			store: store,
			onRefreshMsChanged: local Function(Int is nextMs){
				currentRateMs:set(value: nextMs);
				actCoord:setRefreshMs(ms: nextMs);
			}
		);
		local ProcessCoordinator is procCoord: (processProvider: SystemProcessProvider());
		local DiskCoordinator is diskCoord: (diskProvider: SystemDiskProvider());
		currentRateMs:set(value: shell:refreshRateMs());

		local SignalBag is appBag: ();
		Defer:push(action: { appBag:clear(); });
		appBag:track(slot: 'theme', emitter: shell:themePreset(), collector: shell:themePreset():collect(
			onEmit: local Function(ThemePreset is preset){
				app:setTheme(theme: Theme:forPreset(preset: preset));
			}
		));
		app:setTheme(theme: Theme:forPreset(preset: shell:themePreset():current()));
		app:setRootView(view: AppView(shell: shell, proc: procCoord, disk: diskCoord, activity: actCoord));

		local |Int| is appliedRateMs: shell:refreshRateMs();
		ThreadScope:open(onError: local Function of Boolean(Any is err){
			Output:line(text: "[spectate] sampler error: {{err}}");
			return false;
		}, body: local Function(ThreadScope is scope){
			local SystemProcessProvider is procProv: ();
			local SystemDiskProvider is diskProv: ();
			local SystemCoreCpuReader is cpuProv: ();
			local SystemMemoryProvider is memProv: ();
			local SystemGpuProvider is gpuProv: ();
			local SystemCpuTempProvider is tempProv: ();
			local Function is startTimer: local Function(Int is ms){
				local Int is prevId: activeTimerId:get();
				if { prevId > 0 } then { Time:cancelTimer(timerId: prevId); }
				local Int is nextId: Time:setInterval(scope: scope, ms: ms, count: 0, callback: local Function(){
					snapQ:push(item: ProcessCoordinator:sampleSnapshot(provider: procProv));
					diskSnapQ:push(item: DiskCoordinator:sampleSnapshot(provider: diskProv));
					coreSnapQ:push(item: cpuProv:sample());
					memSnapQ:push(item: memProv:sample());
					gpuSnapQ:push(item: gpuProv:sample());
					tempSnapQ:push(item: tempProv:sampleC());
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
				drainQueues(
					snapQ: snapQ, diskSnapQ: diskSnapQ, coreSnapQ: coreSnapQ,
					memSnapQ: memSnapQ, gpuSnapQ: gpuSnapQ, tempSnapQ: tempSnapQ,
					procCoord: procCoord, diskCoord: diskCoord, actCoord: actCoord
				);
			};
			app:run();
		});
	}
}
