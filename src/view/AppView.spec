#! Package specLangSpectate:view
#! Pure declarative CIMV view for spec-lang-spectate.

## Root [SuitView] bound to [IAppCoordinator].
Class of SuitView is AppView{
	replace [String] is namespace: ['specLangSpectate', 'view'];

	merge [[String]] is using: [
		['base', 'signal', TextEmitter],
		['base', 'struct', Array],
		['base', 'suit', ISuitDialog],
		['base', 'suit', 'layout', [Align, Column, Node, Padding, Row]],
		['base', 'stitch', [Bar, Clickable, ImageSvg, Label, Panel, SuitView, TabContainer]],
		['base', 'wardrobe', AboutDialog],
		['specLangSpectate', 'coordinator', 'interfaces', IAppCoordinator]
	];

	IAppCoordinator is coord;
	local Array of ISuitDialog is appDialogs: Array();

	## Initializes [AppView] with [coord].
	replace Function is init(IAppCoordinator is coord){
		:coord: coord;
		appDialogs:add(item: AboutDialog(open: coord:aboutOpen()));
	}

	local Function of Node is iconButton(
		String | TextEmitter is svg,
		String | TextEmitter is label,
		String is tooltip,
		Function() is onClick
	){
		return Clickable(
			compact: true,
			tooltip: tooltip,
			onClick: onClick,
			child: Row(
				gapPt: 4.0,
				crossAlign: Align:CENTER,
				children: Array([
					ImageSvg(svg: svg, widthPt: 11.0, heightPt: 11.0, useTint: true) as Node,
					Label(text: label) as Node
				])
			)
		);
	}

	## Builds and returns the root widget tree.
	replace Function of Node is onCreate(){
		local TabContainer is tabs: (
			titlesEmitter: coord:tabTitles(),
			selectedIndex: coord:selectedTab(),
			onTabChange: coord:onTabChange,
			pages: Array([
				Panel() as Node,
				Panel() as Node,
				Panel() as Node,
				Panel() as Node
			])
		);
		local Node is themeBtn: iconButton(
			svg: coord:themeIconSvg(),
			label: coord:themeLabel(),
			tooltip: 'Toggle Light / Dark theme',
			onClick: coord:toggleTheme
		);
		local Node is aboutBtn: iconButton(
			svg: coord:aboutIconSvg(),
			label: 'About',
			tooltip: 'About Spectate System Monitor',
			onClick: coord:openAbout
		);
		local Bar is statusBar: (
			leftText: coord:statusText(),
			rightWidgets: Array([
				themeBtn,
				aboutBtn
			]),
			drawTopBorder: true,
			drawBottomBorder: false
		);
		return Column(
			flexFlags: Array([true, false]),
			children: Array([
				Padding(all: 6.0, child: tabs) as Node,
				statusBar as Node
			])
		);
	}

	## Returns the secondary dialogs managed by [AppView].
	replace Function of Array of ISuitDialog is dialogs(){ appDialogs }
}
