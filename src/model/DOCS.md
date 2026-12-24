# `specLangSpectate:model` Symbol Guides

Ownership and purity conventions for Spectate's model layer.

<!-- @before specLangSpectate:model:ProcessSnapshot -->
Models in `specLangSpectate:model` import **zero** UI packages (`base:suit`, `base:scrap`, `base:stitch`, `base:wardrobe`) and perform **zero** I/O. Snapshots are allocated on the background timer thread and transferred across lock-free `>>T<<` queues (`SyncQueue`) to the UI thread for coordinator consumption.
<!-- @end -->

<!-- @before specLangSpectate:model:DiskVolumeRow -->
`DiskVolumeRow` carries pre-formatted strings (`subtitle`, `usageText`, `ioHeading`, `ioRatesText`, `ioTotalsText`) and boolean visibility (`hasIo`) computed in `DiskCoordinator` so `DiskStatusView` stays 100% logic-free (`visible: vol:hasIo`, zero formatting or conditionals in the view).
<!-- @end -->
