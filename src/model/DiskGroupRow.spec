#! Package specLangSpectate:model
#! Reactive display model for a physical disk GroupBox containing its mounted partitions.

## Stable disk group object whose title and partition list update reactively without rebuilding widgets.
Class is DiskGroupRow{
	replace [String] is namespace: ['specLangSpectate', 'model'];

	merge [[String]] is using: [
		['base', 'signal', [ListEmitter, TextEmitter]],
		['specLangSpectate', 'model', DiskVolumeRow]
	];

	local String is _key: '';
	local [String] is lastOrder: [];

	## Reactive GroupBox title (model, media type, and total raw capacity).
	TextEmitter is title: (initial: '');

	## Reactive list of mounted [DiskVolumeRow] partitions belonging to this disk.
	ListEmitter of DiskVolumeRow is partitions: ();

	## Initializes a [DiskGroupRow] keyed by [key] with [title] and initial [partitions].
	replace Function is init(String is key: '', String is title: '', [DiskVolumeRow] is partitions: []){
		_key: key;
		:title: (initial: title);
		:partitions: ();
		setPartitions(rows: partitions);
	}

	## Updates [title] and replaces [partitions] only when the ordered mount keys change.
	Function is update(String is title, [DiskVolumeRow] is rows){
		if { :title:current() != title } then { :title:emit(value: title); }
		setPartitions(rows: rows);
	}

	local Function is setPartitions([DiskVolumeRow] is rows){
		local [String] is nextOrder: [];
		times rows:length() { (Int is i)
			nextOrder:push(item: rows:get(index: i):mount());
		}
		local Boolean is changed: nextOrder:length() != lastOrder:length();
		if { !changed } then {
			times nextOrder:length() { (Int is i)
				if { nextOrder:get(index: i, default: '') != lastOrder:get(index: i, default: '') } then {
					changed: true;
				}
			}
		}
		if { changed } then {
			lastOrder: nextOrder;
			partitions:emit(value: rows);
		}
	}

	## Stable physical disk key (e.g. `'nvme0n1'`).
	Function of String is key(){ _key }
}
