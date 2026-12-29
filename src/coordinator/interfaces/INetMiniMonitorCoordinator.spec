#! Package specLangSpectate:coordinator:interfaces
#! Narrow capability contract for a single network interface mini-monitor window.

## Drives the compact per-interface RX/TX chart, interface metadata, and pin/opacity controls.
Interface of IMiniWindowChrome is INetMiniMonitorCoordinator{
	replace [String] is namespace: ['specLangSpectate', 'coordinator', 'interfaces'];

	merge [[String]] is using: [
		['base', 'signal', [FloatEmitter, ListEmitter, TextEmitter]],
		['specLangSpectate', 'coordinator', 'interfaces', IMiniWindowChrome],
		['specLangSpectate', 'model', ChartSeriesData]
	];

	## Emits unstacked RX and TX [ChartSeriesData] in MB/s.
	ListEmitter of ChartSeriesData is trafficSeries;

	## Emits the auto-scaled upper Y bound in MB/s (minimum `1.0`).
	FloatEmitter is trafficMaxMb;

	## Emits the chart GroupBox title including live RX/TX rates.
	TextEmitter is ratesTitle;

	## Emits link status text (`'Up'` or `'Down'`).
	TextEmitter is statusLabel;

	## Emits link speed text (e.g. `'1000 Mbps'` or `'—'`).
	TextEmitter is speedLabel;

	## Emits hardware MAC address text (or `'—'`).
	TextEmitter is macLabel;

	## Emits primary IPv4 address text (or `'—'`).
	TextEmitter is ipv4Label;

	## Emits primary IPv6 address text (or `'—'`).
	TextEmitter is ipv6Label;

	## Emits cumulative RX/TX byte totals text.
	TextEmitter is totalsLabel;

	## Emits cumulative RX/TX packet counts text.
	TextEmitter is packetsLabel;

	## Emits cumulative RX/TX error and drop counts text.
	TextEmitter is errorsDropsLabel;
}
