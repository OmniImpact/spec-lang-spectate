#! specunit: suite
#! Starter unit tests for spec-lang-spectate.

Class of SpecUnitTest is MainTest{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['specunit', [SpecUnitTest, TestScope, as Assert()]],
		['specLangSpectate', 'coordinator', AppCoordinator]
	];

	replace [Str] is testGroup: ['specLangSpectate'];
	replace TestScope is testScope: TestScope:SURFACE;

	Function is testCoordinatorTabs(){
		local FakeSettingsStore is store: ();
		local AppCoordinator is coord: (store: store);
		local [String] is titles: coord:tabTitles():current();
		Assert:areEqualInt(4, titles:length());
		Assert:areEqualString('Process Tree', titles:get(index: 0, default: ''));
		Assert:areEqualString('Process Grid', titles:get(index: 1, default: ''));
		Assert:areEqualString('Activity Monitor', titles:get(index: 2, default: ''));
		Assert:areEqualString('Disc Status', titles:get(index: 3, default: ''));
		Assert:areEqualInt(0, coord:selectedTab():current());
		Assert:areEqualString('Process Tree', coord:statusText():current());
		coord:onTabChange(idx: 2);
		Assert:areEqualInt(2, coord:selectedTab():current());
		Assert:areEqualString('Activity Monitor', coord:statusText():current());
		coord:onTabChange(idx: 99);
		Assert:areEqualInt(2, coord:selectedTab():current());
		coord:onTabChange(idx: -1);
		Assert:areEqualInt(2, coord:selectedTab():current());
	}

	Function is testThemeToggleAndPersist(){
		local FakeSettingsStore is store: (preset: ThemePreset:LIGHT);
		local AppCoordinator is coord: (store: store, sunIconSvg: '<sun/>', moonIconSvg: '<moon/>');
		Assert:isTrue(coord:themePreset():current() == ThemePreset:LIGHT);
		Assert:areEqualString('Light', coord:themeLabel():current());
		Assert:areEqualString('<sun/>', coord:themeIconSvg():current());

		coord:toggleTheme();
		Assert:isTrue(coord:themePreset():current() == ThemePreset:DARK);
		Assert:areEqualString('Dark', coord:themeLabel():current());
		Assert:areEqualString('<moon/>', coord:themeIconSvg():current());
		Assert:isTrue(store:savedPreset == ThemePreset:DARK);

		coord:toggleTheme();
		Assert:isTrue(coord:themePreset():current() == ThemePreset:LIGHT);
		Assert:areEqualString('Light', coord:themeLabel():current());
		Assert:areEqualString('<sun/>', coord:themeIconSvg():current());
		Assert:isTrue(store:savedPreset == ThemePreset:LIGHT);
	}

	Function is testAboutDialogState(){
		local FakeSettingsStore is store: ();
		local AppCoordinator is coord: (store: store, aboutIconSvg: '<about/>', appIconSvg: '<app/>');
		Assert:isFalse(coord:aboutOpen():current());
		Assert:areEqualString('<about/>', coord:aboutIconSvg():current());
		Assert:areEqualString('<app/>', coord:appIconSvg():current());
		coord:openAbout();
		Assert:isTrue(coord:aboutOpen():current());
		coord:closeAbout();
		Assert:isFalse(coord:aboutOpen():current());
	}
}

Class of ISettingsStore is FakeSettingsStore{
	replace [String] is namespace: ['specLangSpectate', 'tests'];

	merge [[String]] is using: [
		['base', 'fabric', ThemePreset],
		['specLangSpectate', 'coordinator', 'interfaces', ISettingsStore]
	];

	ThemePreset is preset: ThemePreset:LIGHT;
	ThemePreset is savedPreset: ThemePreset:LIGHT;

	replace Function of ThemePreset is loadThemePreset(){ preset }

	replace Function is saveThemePreset(ThemePreset is preset){
		savedPreset: preset;
	}
}
