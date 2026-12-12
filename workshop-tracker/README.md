# Accounting workshop tracker

Snapshot of the external-speaker accounting research workshop schedules at 25 leading
U.S. accounting departments, for Fall 2026 and Spring 2027.

- `data/snapshot.json`: full per-department record (monitor URL, status per term, speakers, notes).
- `data/schools.tsv`, `data/events.tsv`: flat files the dashboard reads.
- `research/`: per-group research JSON, the source the data files are built from.
- `build_tsv.py`: turns `research/` into the files above.
- `build_offline.py`: writes `export/` (offline dashboard HTML, Excel workbook, CSVs).
- `HANDOFF.md`: state of the work and next steps, for a session continuing it.
- `index.html`: the dashboard page (Claude dashboard artifact).

Each department's `monitor_url` is the page to recheck. A daily check would re-fetch those
pages, compare against `data/snapshot.json`, and refresh the dashboard's two data files.
The check needs the "Accounting workshop tracker" cloud environment, which allows the schools' hosts.
