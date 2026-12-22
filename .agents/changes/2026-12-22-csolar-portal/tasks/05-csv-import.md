---
id: 05
dependencies:
- 01
---

# Task 05: CSV history import

The data scraped from the RCT portal becomes history in the new portal.

## Outcome

Every 5-min row and daily value in the scraper CSVs is converted once, with the date taken from the row, and can be uploaded repeatedly without duplicates.

Commit subject: `✨ (import): Load RCT portal history from scraper CSVs`

## References

* `design.md#history-data-import-rules`
* CSV source: `local/site.md`
* Touches: `tools/csv_import/`, `features/csv_import.feature`

## Work

* [ ] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [ ] Parse both header types; convert kW to W and Berlin time to UTC; deduplicate by timestamp, prefer a file whose name matches the row date
* [ ] Upload in limited batches, with a dry run that writes payloads to disk
* [ ] Use synthetic or anonymised golden files; commit no household CSVs

## Verification

* [ ] A mislabelled `Energie` file is imported under the dates of its rows
* [ ] The repeated hour in autumn yields two distinct UTC values
* [ ] A dry run over the real CSVs reports the day counts listed in `local/site.md`
* [ ] All payloads pass the schema
* [ ] All hooks and checks pass
