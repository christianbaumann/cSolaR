---
id: 1
dependencies: []
---

# Task 1: Screenshots with invented data

Outcome: Four screenshots of the real UI, free of household data, ready to embed.

## References

* `design.md#four-screenshots-light-theme`
* `design.md#invented-data`
* `design.md#one-off-capture-script`
* `design.md#screenshot-approval`
* Writes `docs/img/*.png`
* Reads `tests/e2e/serve.py`, `tests/python/website.py`, `tests/e2e/steps/`, `contract/`
* Feature files (read only): `features/flow.feature`, `stats.feature`, `power.feature`, `energy.feature`

## Work

* [ ] Start the test instance under the test lock (`.claude/rules/delivery-workflow.md`); leave the database up
* [ ] Seed an invented sunny day and enough earlier days for month statistics through `api/ingest.php`; create a throwaway account
* [ ] Capture light theme with an uncommitted script outside the repository: overview (computer), power report, energy report, overview (phone)
* [ ] Show them to the user; retake until approved
* [ ] Commit only the paths above on `main` (gitmoji subject), push

## Verification

* [ ] Four PNGs: `overview.png`, `power.png`, `energy.png`, `overview-phone.png`
* [ ] Overview shows "Online", moving flow and complete statistics; reports have no "Daten lückenhaft"
* [ ] No real names, hosts or household values; each file under 500 KB
* [ ] No script or code committed
* [ ] User approved
* [ ] `pre-push` green
