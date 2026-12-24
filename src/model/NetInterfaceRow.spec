#! Package specLangSpectate:model
#! Pre-formatted display payload for a network interface row on the System & Network tab.

## Immutable view payload emitted for each active network interface.
Class is NetInterfaceRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	## Interface name (e.g. `'enp5s0'`, `'wlan0'`).
	String is name: '';
	## Formatted link state and speed (e.g. `'Up · 1000 Mbps'` or `'Down'`).
	String is statusText: '';
	## Formatted live RX/TX throughput string (e.g. `'RX 1.2 MB/s · TX 0.4 MB/s'`).
	String is ratesText: '';
	## Formatted cumulative RX/TX totals string (e.g. `'Total: 4.2 GB RX · 1.1 GB TX'`).
	String is totalsText: '';
}
