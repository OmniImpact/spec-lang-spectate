#! Package specLangSpectate:model
#! Immutable unified sample bundle passed from the background sampler thread to the UI thread.

## Combines all periodic OS telemetry snapshots into one single queue payload.
Class is SystemSampleBundle{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'sys', [GpuStats, MemoryStats]],
		['specLangSpectate', 'model', [CoreCpuSnapshot, DiskSnapshot, NetworkSnapshot, ProcessDetailSnapshot, ProcessSnapshot]]
	];

	local ProcessSnapshot is _procs: ();
	local DiskSnapshot is _disk: ();
	local CoreCpuSnapshot is _coreCpu: ();
	local MemoryStats is _memory: ();
	local GpuStats is _gpu: ();
	local Float is _cpuTempC: -1.0;
	local Int is _cpuFreqMhz: -1;
	local NetworkSnapshot is _network: ();
	local [ProcessDetailSnapshot] is _miniSnapshots: [];

	## Initializes an immutable [SystemSampleBundle].
	replace Function is init(
		ProcessSnapshot is procs: (),
		DiskSnapshot is disk: (),
		CoreCpuSnapshot is coreCpu: (),
		MemoryStats is memory: (),
		GpuStats is gpu: (),
		Float is cpuTempC: -1.0,
		Int is cpuFreqMhz: -1,
		NetworkSnapshot is network: (),
		[ProcessDetailSnapshot] is miniSnapshots: []
	){
		_procs: procs;
		_disk: disk;
		_coreCpu: coreCpu;
		_memory: memory;
		_gpu: gpu;
		_cpuTempC: cpuTempC;
		_cpuFreqMhz: cpuFreqMhz;
		_network: network;
		_miniSnapshots: miniSnapshots;
	}

	## Process snapshot.
	Function of ProcessSnapshot is procs(){ _procs }

	## Disk partition and I/O snapshot.
	Function of DiskSnapshot is disk(){ _disk }

	## Per-core cumulative CPU tick snapshot.
	Function of CoreCpuSnapshot is coreCpu(){ _coreCpu }

	## Host memory and swap statistics.
	Function of MemoryStats is memory(){ _memory }

	## Host GPU usage and memory statistics.
	Function of GpuStats is gpu(){ _gpu }

	## CPU package temperature in Celsius (`-1.0` when unavailable).
	Function of Float is cpuTempC(){ _cpuTempC }

	## CPU frequency in MHz (`-1` when unavailable).
	Function of Int is cpuFreqMhz(){ _cpuFreqMhz }

	## Host status and network interface counters snapshot.
	Function of NetworkSnapshot is network(){ _network }

	## Per-PID / group snapshots for open mini-monitor windows.
	Function of [ProcessDetailSnapshot] is miniSnapshots(){ _miniSnapshots }
}
