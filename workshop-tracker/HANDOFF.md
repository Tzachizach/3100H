# Handoff: accounting workshop tracker

Read this first. It is written for a Claude session running on Tzachi's Mac mini, in the
folder that holds these files, with Claude in Chrome available.

## The goal

Track the external-speaker accounting research workshop (seminar / colloquium) schedules of
leading U.S. accounting departments for **Fall 2026** and **Spring 2027**, and show the invited
speakers (name, home institution, date, paper) on a dashboard. Spring 2027 is the main interest.
Later, possibly a daily check for updates (not set up yet: Tzachi said "no daily schedule yet").

## State as of Dec 12, 2026 (first snapshot)

- 25 departments were researched; **Ohio State (the home department) is excluded from the dashboard**
  at Tzachi's request, so 24 are shown.
- Spring 2027 speakers public at 7: Chicago Booth, Stanford, Cornell, NYU Stern, Indiana, Berkeley, Columbia.
- Fall 2026 speakers listed at 13.
- 113 invitee slots in total (65 fall, 48 spring). Booth's internal Monday-noon presenter slots are excluded
  (they carry a `"slot"` field in `research/group1.json`).
- Booth and Stanford are on quarters: their "Spring 2027" column includes Winter 2027.
- 6 invitees are "search only" (Berkeley's Fall 2026 talks, which have since dropped off its
  page): taken from a search engine's copy of the official page.

## Done: the four pages that block automated checks

Columbia, Michigan, Harvard and Notre Dame were read by hand in Chrome on Dec 12, 2026 and merged
(their events carry `"status_note": "... checked by hand in Chrome"`). Decisions made:
- Columbia lists Sinja Leonelli on "Friday, December 11, 2025" inside its 2026-27 list: recorded as 2026-12-11.
  Its "Friday, September 26, 2026" (a Saturday) is kept as shown, with a note.
- Columbia spells "Richard Sload": recorded as Richard Sloan (USC), with the page spelling in the note.
- Michigan's Kapnick page shows month/day only: dates recorded as Fall 2026, flagged "Year not shown on page".
- Harvard's Fall 2026 talks sit under the page's "Past" filter; "Upcoming (0)" for spring.
- Notre Dame: only Wangerin (Nov 13) for 2026-27, from the Mendoza events calendar.

These four pages also need a hand check in Chrome for any future update; automated checks are refused.

## Possible next steps (ask Tzachi first)

- A daily (or weekly) recheck of the monitor URLs for changes, especially new Spring 2027 lists.
  Tzachi said "no daily schedule yet".
- Confirm Michigan's year and Columbia's two odd dates if they matter.

## Files

- `research/group1..5.json`: the source of truth, one object per department (monitor URL,
  per-term status, speakers, notes). Edit these, then rebuild.
- `build_tsv.py`: research JSON → `data/schools.tsv`, `data/events.tsv`, `data/snapshot.json`.
  Holds the speaker-name aliases, home-institution normalization and the Ohio State exclusion.
- `build_offline.py`: data → `export/` (offline dashboard HTML, Excel workbook, two CSVs).
- `index.html`: the dashboard page as stored in the online dashboard.
- `vendor/d3.min.js`: d3 v7, used by the offline HTML.

Rebuild:

```
python3 build_tsv.py research data "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
python3 build_offline.py vendor/d3.min.js export
```

## The online dashboard

https://claude.ai/artifact/JKs6cx4ZyBTCgibbn6rQkt (artifact slug `8c4d9e4e-a174-4d2e-af95-e1b641d53cc5`,
a "Data" dashboard, private to Tzachi). It reads two attached files:

- dataset `datasets/schools` ← `data/schools.tsv`
- dataset `datasets/events` ← `data/events.tsv`

To refresh it with the claude-artifacts tools: `upload_asset` each TSV under a `.txt` name
(`.tsv` is refused), then `db_write` an `update` of `datasets/schools` / `datasets/events`
setting `source: {kind: "file", url: "<new /_blob/... url>", name: "<schools|events>.tsv", format: "tsv"}`
and `updated: {at: <ISO time now>, by: "..."}` (read each document first for its version).
The page itself is the document `files/index.html` (`{text: <index.html>}`); read it again before
changing it, since Tzachi may edit its words by hand.

## Ground rules used so far

- Never record a speaker not seen on a page; say where each came from.
- Brown bags, internal series and conferences go in notes, not as invitees.
- Do not try to get around a site's bot protection with automated requests; use Chrome as a person would.
- The cloud environment "Accounting workshop tracker" (claude.ai) allows the schools' hosts if a
  cloud session is ever used for a daily check; a session on the Mac needs nothing.
