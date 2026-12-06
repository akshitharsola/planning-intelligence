# Source Inventory

Per-council/region planning data sources: URLs, file formats, update cadence.
Populated incrementally — Galway City and County entries added in Task 6/9;
every council after that is appended by the `/onboard-council` skill's
`source-onboarding` subagent.

## Galway City

(added in Task 6)

## Galway County

- **Weekly-list page** (`config.galway.county.weekly_list_url`): plain HTML,
  PDF download links, scraped with `src/sources/galway/county/scraper.py`.
  URL needs confirmation by `source-onboarding` subagent before relying on
  it in production — placeholder per spec section 5.2.
- **ePlanning listing** (`config.galway.county.eplanning_endpoint`):
  `SearchListing/RECEIVED` etc., rolling 7-42 day window. Captured in config
  for future use; not yet implemented as an acquirer in this foundation pass.
- **ArcGIS open-data layers**: historical/geospatial backfill, referenced in
  dev-plan section 3.2. Not yet implemented.
- **Parser family**: `pdf_table_lines`, same family as Galway City pending
  confirmation against real sample PDFs (dev-plan section 3.2's "rich
  geospatial context" note implies similar tabular structure, but this is
  an assumption to verify, not a guarantee).

## Clare County

- **Weekly-list page** (`config.clare.county.weekly_list_url`):
  `https://www.clarecoco.ie/planning-and-building/make-planning-application/search-planning-applications/planning-lists`
  — plain server-rendered Drupal Views HTML table (`Week Number | Date | File(s)`)
  with direct PDF links, filterable by year via `?pnl_year=YYYY` (2020–2026
  selector; verified 2026 contains weeks `2026-01`–`2026-48` / 360 PDFs and
  2025 contains weeks `2025-23`–`2025-52` / 229 PDFs). Scraped with
  `src/sources/clare/county/scraper.py`.
- **URL pattern & cadence**: Published **weekly** (Sunday week-ending dates in
  2026; verified consecutive weeks up to week 48 ending 29 November 2026).
  PDFs live at `/sites/default/files/planning-notices-lists/{year}-{week:02d}/{filename}`.
  From week `2026-04` onward, filenames use `{Category}{DDMMYY}.pdf` with
  occasional Drupal deduplication suffixes (`_0`, `_0_0`, e.g.
  `Received160826_0.pdf`, `AppealLodged230126_0_0.pdf`). Earlier weeks
  (`2026-01`–`2026-03` and 2025) use slugified hyphenated filenames (e.g.
  `received-for-week-ending-16th-january-2026-59444.pdf`). Observed categories:
  Received, Granted, Refused, Withdrawn, Invalid, Further Information Received
  (`Furtherinforec`), Further Information Requested (`Furtherinforeq`),
  Appeals Lodged (`AppealLodged`), Decisions Notified (`Decisionnotified`),
  plus two REDIII lists (`ReceivedREDIII`, `REDIIICompletenessCheck`).
- **Format & parser family**: Confirmed `pdf_table_lines` across real
  downloaded samples for all 9 weekly-list categories under
  `data/clare/county/temp/samples/` (`Received291126.pdf`, `Received221126.pdf`,
  `Granted291126.pdf`, `Refused151126.pdf`, `Withdrawn291126.pdf`,
  `Invalid151126.pdf`, `Furtherinforec291126.pdf`, `Furtherinforeq291126.pdf`,
  `AppealLodged291126.pdf`, `Decisionnotified221126.pdf`). All are landscape
  A4 iPlan-style PDFs with a real selectable text layer and ruled rectangular
  table cells. Notable quirks handled by `clare_county.py` and `county.yaml`:
  multi-page continuation rows on long descriptions, 2-column control-report
  summary tables on Withdrawn PDFs, `APPN. RECEIVED` on Withdrawn/FI Requested,
  and `DECISION DATE` vs `DECISION` on Appeals Lodged/Decisions Notified.
- **ePlanning portal**: Linked from the weekly-list page
  (`http://www.eplanning.ie/ClareCC/searchtypes`, `SearchListing/RECEIVED`,
  `SearchListing/DUE`, `SearchListing/MADE`). Captured for future reference;
  not implemented as an acquirer in this onboarding pass.
