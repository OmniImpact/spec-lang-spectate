#! Package specLangSpectate:view
#! Disk Status tab view grouping block-device I/O with each partition's GroupBox.

## Builds the scrollable Disk Status tab page bound to [IDiskCoordinator].
Class is DiskStatusView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'scrap', ScrollView],
		['base', 'signal', SignalBag],
		['base', 'stitch', [Bar, GroupBox, Label, Panel, ProgressBar]],
		['base', 'struct', Array],
		['base', 'suit', 'layout', [Align, Column, Node, Padding, Row]],
		['specLangSpectate', 'coordinator', 'interfaces', IDiskCoordinator],
		['specLangSpectate', 'model', [DiskIoRow, DiskVolumeRow]]
	];

	local held Function of Node is buildIoSection(String is device, String is ratesText, String is totalsText, Float is activityRatio){
		return Column(
			gapPt: 3.0,
			children: Array([
				Row(
					gapPt: 6.0,
					crossAlign: Align:CENTER,
					children: Array([
						Label(text: "I/O ({{device}})", bold: true) as Node,
						Label(text: ratesText) as Node
					])
				) as Node,
				ProgressBar(value: activityRatio, showPercent: true, minWidthPt: 120.0, heightPt: 10.0) as Node,
				Label(text: totalsText) as Node
			])
		);
	}

	local held Function of Node is buildVolumeBox(DiskVolumeRow is vol){
		local Array of Node is body: Array([
			Label(text: vol:subtitle) as Node,
			ProgressBar(value: vol:usedRatio, showPercent: true, minWidthPt: 120.0, heightPt: 14.0) as Node,
			Label(text: vol:usageText) as Node
		]);
		if { vol:hasIo } then {
			body:add(item: Panel(
				paddingPt: 6.0,
				child: DiskStatusView:buildIoSection(
					device: vol:ioDevice,
					ratesText: vol:ioRatesText,
					totalsText: vol:ioTotalsText,
					activityRatio: vol:ioActivityRatio
				)
			) as Node);
		}
		return GroupBox(
			title: vol:mount,
			paddingPt: 8.0,
			child: Column(gapPt: 4.0, children: body) as Node
		);
	}

	local held Function of Node is buildUnmatchedIoCard(DiskIoRow is row){
		return Panel(
			paddingPt: 6.0,
			child: DiskStatusView:buildIoSection(
				device: row:device,
				ratesText: row:ratesText,
				totalsText: row:totalsText,
				activityRatio: row:activityRatio
			)
		);
	}

	local held Function is disposeChildren(Column is col){
		local Int is n: col:children:length();
		times n { (Int is i)
			col:children:get(index: i):dispose();
		}
	}

	local held Function is rebuildVolumeList(Column is col, [DiskVolumeRow] is rows){
		DiskStatusView:disposeChildren(col: col);
		local Array of Node is boxes: Array();
		times rows:length() { (Int is i)
			boxes:add(item: DiskStatusView:buildVolumeBox(vol: rows:get(index: i, default: DiskVolumeRow())));
		}
		col:setChildren(children: boxes);
		col:markLayoutDirty();
		col:invalidate();
	}

	local held Function is rebuildUnmatchedList(Column is col, [DiskIoRow] is rows){
		DiskStatusView:disposeChildren(col: col);
		local Array of Node is cards: Array();
		times rows:length() { (Int is i)
			cards:add(item: DiskStatusView:buildUnmatchedIoCard(row: rows:get(index: i, default: DiskIoRow())));
		}
		col:setChildren(children: cards);
		col:markLayoutDirty();
		col:invalidate();
	}

	## Returns the Disk Status tab page bound to [disk], tracking subscriptions in [bag].
	held Function of Node is build(IDiskCoordinator is disk, SignalBag is bag){
		local Column is volCol: (gapPt: 8.0);
		DiskStatusView:rebuildVolumeList(col: volCol, rows: disk:volumes():current());
		bag:track(slot: 'diskVols', emitter: disk:volumes(), collector: disk:volumes():collect(
			onEmit: local Function([DiskVolumeRow] is nextRows){
				DiskStatusView:rebuildVolumeList(col: volCol, rows: nextRows);
			}
		));
		local Column is unmatchedCol: (gapPt: 6.0);
		DiskStatusView:rebuildUnmatchedList(col: unmatchedCol, rows: disk:unmatchedIo():current());
		bag:track(slot: 'diskOtherIo', emitter: disk:unmatchedIo(), collector: disk:unmatchedIo():collect(
			onEmit: local Function([DiskIoRow] is nextRows){
				DiskStatusView:rebuildUnmatchedList(col: unmatchedCol, rows: nextRows);
			}
		));
		local Node is otherBox: GroupBox(
			title: 'Other Devices',
			paddingPt: 8.0,
			visible: disk:hasUnmatchedIo(),
			child: unmatchedCol as Node
		);
		local Node is content: Padding(
			all: 6.0,
			child: Column(
				gapPt: 8.0,
				children: Array([
					volCol as Node,
					otherBox
				])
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
			children: Array([
				framed,
				footer
			])
		);
	}
}
