#! Package specLangSpectate:coordinator:interfaces
#! Narrow capability contract for the System & Network tab.

## Drives host identity/vitals, unstacked RX/TX network chart, and interface rows.
Interface is ISystemNetworkCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'chart', ChartSeries],
		['base', 'signal', [FloatEmitter, ListEmitter, TextEmitter]],
		['specLangSpectate', 'model', NetInterfaceRow]
	];

	## Emits the host machine name.
	##
	## @return: Reactive text emitter of the hostname.
	Function of TextEmitter is hostnameLabel();

	## Emits the operating system display name.
	##
	## @return: Reactive text emitter of the OS name.
	Function of TextEmitter is osLabel();

	## Emits the kernel release string.
	##
	## @return: Reactive text emitter of the kernel release.
	Function of TextEmitter is kernelLabel();

	## Emits the host CPU architecture string.
	##
	## @return: Reactive text emitter of the CPU architecture.
	Function of TextEmitter is archLabel();

	## Emits the CPU model string.
	##
	## @return: Reactive text emitter of the CPU model.
	Function of TextEmitter is cpuLabel();

	## Emits the primary GPU model string.
	##
	## @return: Reactive text emitter of the GPU model.
	Function of TextEmitter is gpuLabel();

	## Emits the formatted live host uptime string.
	##
	## @return: Reactive text emitter of formatted uptime.
	Function of TextEmitter is uptimeLabel();

	## Emits the formatted 1/5/15-minute load averages.
	##
	## @return: Reactive text emitter of load averages.
	Function of TextEmitter is loadAvgLabel();

	## Emits the network chart GroupBox title including live aggregate RX/TX rates.
	##
	## @return: Reactive text emitter of the network chart title.
	Function of TextEmitter is networkTitle();

	## Emits unstacked RX and TX [ChartSeries] in MB/s for the line chart.
	##
	## @return: Reactive list emitter of `[RX, TX]` series.
	Function of ListEmitter of ChartSeries is networkSeries();

	## Emits the auto-scaled upper Y bound in MB/s (minimum `1.0`).
	##
	## @return: Reactive float emitter for the network chart Y ceiling.
	Function of FloatEmitter is networkMaxMb();

	## Emits formatted rows for each non-loopback network interface.
	##
	## @return: Reactive list emitter of [NetInterfaceRow] view payloads.
	Function of ListEmitter of NetInterfaceRow is interfaces();

	## Emits the footer summary text (interface count and cumulative RX/TX totals).
	##
	## @return: Reactive text emitter for the System & Network footer bar.
	Function of TextEmitter is footerSummary();
}
