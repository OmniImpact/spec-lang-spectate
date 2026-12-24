#! Package specLangSpectate:view
#! Pure declarative Disk Status tab view grouping block-device I/O with each partition's GroupBox.

## Builds the scrollable Disk Status tab page bound to [IDiskCoordinator].
Class is DiskStatusView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'scrap', ScrollView],
		['base', 'stitch', [Bar, GroupBox, Label, ListColumn, Panel, ProgressBar]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Align, Column, Node, Padding, Row]],
		['specLangSpectate', 'coordinator', 'interfaces', IDiskCoordinator],
		['specLangSpectate', 'model', [DiskIoRow, DiskVolumeRow]],
		['specLangSpectate', 'util', MonitorLabels]
	];

	local held Function of Node is buildIoSection(String is heading, String is ratesText, String is totalsText, Float is activityRatio){
		return Column(
			gapPt: 3.0,
			children: Array([
				Row(
					gapPt: 6.0,
					crossAlign: Align:CENTER,
					children: Array([
						Label(text: heading, bold: true) as Node,
						Label(text: ratesText) as Node
					])
				) as Node,
				ProgressBar(value: activityRatio, showPercent: true, minWidthPt: 120.0, heightPt: 10.0) as Node,
				Label(text: totalsText) as Node
			])
		);
	}

	local held Function of Node is buildVolumeBox(DiskVolumeRow is vol){
		local Node is ioPanel: Panel(
			paddingPt: 6.0,
			visible: vol:hasIo,
			child: DiskStatusView:buildIoSection(
				heading: vol:ioHeading,
				ratesText: vol:ioRatesText,
				totalsText: vol:ioTotalsText,
				activityRatio: vol:ioActivityRatio
			)
		);
		return GroupBox(
			title: vol:mount,
			paddingPt: 8.0,
			child: Column(
				gapPt: 4.0,
				children: Array([
					Label(text: vol:subtitle) as Node,
					ProgressBar(value: vol:usedRatio, showPercent: true, minWidthPt: 120.0, heightPt: 14.0) as Node,
					Label(text: vol:usageText) as Node,
					ioPanel
				])
			) as Node
		);
	}

	local held Function of Node is buildUnmatchedIoCard(DiskIoRow is row){
		return Panel(
			paddingPt: 6.0,
			child: DiskStatusView:buildIoSection(
				heading: row:heading,
				ratesText: row:ratesText,
				totalsText: row:totalsText,
				activityRatio: row:activityRatio
			)
		);
	}

	## Returns the pure declarative Disk Status tab page bound to [disk].
	##
	## @param disk: Disk Status coordination contract supplying volume and unmatched I/O emitters.
	## @return: Declarative Disk Status [Node] tree.
	held Function of Node is build(IDiskCoordinator is disk){
		local ListColumn of DiskVolumeRow is volCol: (
			items: disk:volumes(),
			gapPt: 8.0,
			itemBuilder: DiskStatusView:buildVolumeBox
		);
		local ListColumn of DiskIoRow is unmatchedCol: (
			items: disk:unmatchedIo(),
			gapPt: 6.0,
			itemBuilder: DiskStatusView:buildUnmatchedIoCard
		);
		local Node is otherBox: GroupBox(
			title: MonitorLabels:OTHER_DEVICES,
			paddingPt: 8.0,
			visible: disk:hasUnmatchedIo(),
			child: unmatchedCol as Node
		);
		local Node is content: Padding(
			all: 6.0,
			child: Column(
				gapPt: 8.0,
				children: Array([volCol as Node, otherBox])
			)
		);
		local Node is scroll: ScrollView(child: content, horizontal: false, compact: true);
		local Node is framed: Panel(paddingPt: 2.0, child: scroll);
		local Node is footer: Bar(
			leftText: disk:summary(),
			drawTopBorder: true,
			drawBottomBorder: false
		);
		return Column(
			flexFlags: Array([true, false]),
			children: Array([framed, footer])
		);
	}
}
