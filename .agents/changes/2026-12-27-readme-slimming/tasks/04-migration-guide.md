---
id: 4
dependencies: []
---

# Task 4: Migration guide

Outcome: History import, gap fill and the real-data check are in `docs/migration.md`.

## References

* `design.md#tighten-moved-text`
* `design.md#fixed-link-targets`
* Writes `docs/migration.md`
* Source: `README.md` sections History import, Gap fill, Check with real data
* Feature files (read only): `features/csv_import.feature`, `csv_import_upload.feature`, `gapfill.feature`

## Work

* [ ] Move the three sections, tighten wording, keep facts and commands
* [ ] Adjust links to the fixed targets and relative paths (`../`)
* [ ] Commit only the paths above on `main` (gitmoji subject), push

## Verification

* [ ] Every fact and command of the three README sections is present
* [ ] Code blocks unchanged
* [ ] `README.md` untouched
* [ ] `pre-push` green
