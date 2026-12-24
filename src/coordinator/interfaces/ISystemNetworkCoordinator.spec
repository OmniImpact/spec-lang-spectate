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
	TextEmitter is hostnameLabel;

	## Emits the operating system display name.
	TextEmitter is osLabel;

	## Emits the kernel release string.
	TextEmitter is kernelLabel;

	## Emits the host CPU architecture string.
	TextEmitter is archLabel;

	## Emits the CPU model string.
	TextEmitter is cpuLabel;

	## Emits the primary GPU model string.
	TextEmitter is gpuLabel;

	## Emits the formatted live host uptime string.
	TextEmitter is uptimeLabel;

	## Emits the formatted 1/5/15-minute load averages.
	TextEmitter is loadAvgLabel;

	## Emits the network chart GroupBox title including live aggregate RX/TX rates.
	TextEmitter is networkTitle;

	## Emits unstacked RX and TX [ChartSeries] in MB/s for the line chart.
	ListEmitter of ChartSeries is networkSeries;

	## Emits the auto-scaled upper Y bound in MB/s (minimum `1.0`).
	FloatEmitter is networkMaxMb;

	## Emits formatted rows for each non-loopback network interface.
	ListEmitter of NetInterfaceRow is interfaces;

	## Emits the footer summary text (interface count and cumulative RX/TX totals).
	TextEmitter is footerSummary;
}
