# Decisions log

- 2026-12-12: The 311 listings were exported from the data embedded in index.html (page reviewed 1 Dec 2026) to `data/placements.csv`, losslessly: a round trip reproduces the embedded data exactly.
- 2026-12-12: The page keeps an embedded copy of the data (rebuilt from the CSV by `tools/build.py`) instead of fetching a file, so it looks and behaves exactly as before and still works when opened from a folder. `data/placements.json` is also written for anyone who wants the data.
- 2026-12-12: The first build marked 8 Open/Rolling roles as Closed because their closing dates had passed. The page already did this on screen, so nothing visible changed.
- 2026-12-12: The link check reports `blocked 4xx` separately from `dead`, because many job sites refuse scripts but work in a browser. Rows are never deleted automatically.
- 2026-12-12: No new listings were added in this pass; verifying the 74 "Unknown" and 84 "Expected to open" rows is task 2 and 3 in docs/NEXT.md.
