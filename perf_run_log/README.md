# Performance tables

Refreshed 16 experiment collections from the saved results in `../run_log`.
Copied 2126 report artifacts and verified every copy with SHA-256.

Folder paths mirror `run_log`. Each current collection has `performance_summary.pdf`, `performance_summary_vs_spy.pdf`, PNG previews, and CSV/JSON statistics in `performance_tables`.

Existing performance exports, spreadsheets, statistical summaries, training-progress tables, training replay tables, and archived table snapshots are also copied with their original paths. These additional exports retain their existing content and timestamps; current refreshed summaries are at each collection root and directly inside its `performance_tables` folder.

FullStockSP500 is the SPY benchmark itself. Its SPY-relative report shows zero by construction using the same saved curve and windows; it is not an independent strategy comparison.

The legacy FULL_RUN_Narrow reports use the year, seed and search method verified in each saved run log. Year labels follow the training-start-year convention.

`manifest.json` lists refreshed collections, source-relative filenames, sizes and checksums.
