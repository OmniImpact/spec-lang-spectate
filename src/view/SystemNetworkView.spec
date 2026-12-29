#! Package specLangSpectate:view
#! Pure declarative System & Network tab view (host details, unstacked RX/TX line chart, interfaces).

## Builds the System & Network tab page bound to [ISystemNetworkCoordinator] and [ChartUiAdapter].
Class is SystemNetworkView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'fabric', StrokeStyle],
		['base', 'stitch', [Bar, Clickable, GroupBox, Label, Line, ListColumn, ScrollView]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Align, Column, Node, Padding, Row]],
		['specLangSpectate', 'adapter', ChartUiAdapter],
		['specLangSpectate', 'coordinator', 'interfaces', [IChartWindowCoordinator, ISystemNetworkCoordinator]],
		['specLangSpectate', 'model', NetInterfaceRow],
		['specLangSpectate', 'util', MonitorLabels],
		['specLangSpectate', 'view', [NetworkChartBox, ViewChrome, WindowControlChrome]]
	];

	local held Function of Node is buildHostBox(ISystemNetworkCoordinator is sysNet){
		local Node is leftCol: Column(
			gapPt: 3.0,
			children: Array([
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_HOST, valEmitter: sysNet:hostnameLabel),
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_OS, valEmitter: sysNet:osLabel),
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_KERNEL, valEmitter: sysNet:kernelLabel),
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_ARCH, valEmitter: sysNet:archLabel)
			])
		);
		local Node is rightCol: Column(
			gapPt: 3.0,
			children: Array([
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_CPU, valEmitter: sysNet:cpuLabel),
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_GPU, valEmitter: sysNet:gpuLabel),
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_UPTIME, valEmitter: sysNet:uptimeLabel),
				ViewChrome:infoPair(keyLabel: MonitorLabels:KEY_LOAD, valEmitter: sysNet:loadAvgLabel)
			])
		);
		return GroupBox(
			title: MonitorLabels:HOST_DETAILS,
			paddingPt: 8.0,
			child: Row(
				gapPt: 20.0,
				flexFlags: Array([false, true]),
				children: Array([leftCol, rightCol])
			) as Node
		);
	}

	local held Function of Node is buildIfaceRow(NetInterfaceRow is row){
		local Node is nameLink: Clickable(
			compact: true,
			showChrome: false,
			padXPt: 0.0,
			padYPt: 0.0,
			tooltip: MonitorLabels:TIP_IFACE_OPEN,
			onClick: row:onSelect(),
			child: Label(text: row:name(), bold: true, underline: true) as Node
		);
		local Node is leader: Line(
			orientation: 0,
			thicknessPt: 1.0,
			style: StrokeStyle:DOTTED
		);
		return Padding(
			left: 4.0, right: 4.0, top: 2.0, bottom: 2.0,
			child: Row(
				gapPt: 6.0,
				crossAlign: Align:CENTER,
				flexFlags: Array([false, false, false, true, false]),
				children: Array([
					nameLink,
					Label(text: row:statusText, muted: true) as Node,
					Label(text: row:ratesText) as Node,
					leader,
					Label(text: row:totalsText, muted: true) as Node
				])
			) as Node
		);
	}

	## Returns the pure declarative System & Network tab page bound to [sysNet] and [charts].
	##
	## @param sysNet: System & Network coordination contract supplying host vitals and network series.
	## @param charts: Chart UI adapter mapping pure series data to `ChartSeries`.
	## @return: Declarative System & Network [Node] tree.
	held Function of Node is build(ISystemNetworkCoordinator is sysNet, ChartUiAdapter is charts){
		local ListColumn of NetInterfaceRow is ifaceCol: (
			items: sysNet:interfaces,
			gapPt: 2.0,
			itemBuilder: SystemNetworkView:buildIfaceRow
		);
		local Node is ifaceScroll: ScrollView(
			child: Padding(all: 4.0, child: ifaceCol as Node),
			horizontal: false,
			compact: true
		);
		local Node is ifaceBox: GroupBox(
			title: MonitorLabels:NETWORK_INTERFACES,
			paddingPt: 6.0,
			child: ifaceScroll
		);
		local Node is body: Padding(
			bottom: 6.0,
			child: Column(
				gapPt: 6.0,
				flexFlags: Array([false, true, true]),
				children: Array([
					SystemNetworkView:buildHostBox(sysNet: sysNet),
					NetworkChartBox:build(
						title: sysNet:networkTitle,
						series: sysNet:networkSeries,
						maxMb: sysNet:networkMaxMb,
						charts: charts
					),
					ifaceBox
				])
			) as Node
		);
		local IChartWindowCoordinator is win: sysNet:windowControl();
		local Node is winBtn: WindowControlChrome:build(
			label: win:windowLabel,
			input: win:windowInput,
			open: win:windowPopoverOpen,
			onToggle: win:toggleWindowPopover,
			onChange: win:onWindowInputChange,
			onSubmit: win:applyWindowSeconds,
			onApply: win:applyPendingWindowSeconds
		);
		local Node is footer: Bar(
			leftText: sysNet:footerSummary,
			rightWidgets: Array([winBtn]),
			drawTopBorder: true,
			drawBottomBorder: false
		);
		return Column(
			flexFlags: Array([true, false]),
			children: Array([body, footer])
		);
	}
}
