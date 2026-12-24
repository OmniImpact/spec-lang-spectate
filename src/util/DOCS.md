# `specLangSpectate:util` Symbol Guides

Implementation details and edge-case notes for Spectate's helpers and OS adapters.

<!-- @before specLangSpectate:util:SystemCoreCpuReader -->
Reads `/proc/stat` on Linux and sums columns 1..8 (`user`, `nice`, `system`, `idle`, `iowait`, `irq`, `softirq`, `steal`), intentionally capping before columns 9–10 (`guest`, `guest_nice`) because Linux already accounts guest ticks inside `user` and `nice`.
<!-- @end -->

<!-- @before specLangSpectate:util:AppConfigStore -->
Persists preferences as native JSON types (`String`, `Int`, `Boolean`) under the platform's user config directory (`spectate/settings.json`) while preserving unrelated keys on each update. Implements both `IShellSettingsStore` and `IActivitySettingsStore`.
<!-- @end -->

<!-- @before specLangSpectate:util:ProcessMatcher:matches -->
Evaluates matches in order: exact case-insensitive substring on process name, PID, or user; then bounded Levenshtein edit distance (threshold `1` for 2–3 chars, `2` for 4–6 chars, `3` for 7+ chars) against both the full process name and a query-length prefix window so partial typos match long names as you type.
<!-- @end -->
