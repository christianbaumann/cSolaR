---
id: 11
dependencies:
- 02
- 07
---

# Task 11: Report: power chart and export

A user can inspect the course of a day.

## Outcome

For today, yesterday or up to two consecutive days, the user sees 5-min power and battery charge as selectable series and exports them.

Commit subject: `✨ (reports): Chart 5-minute power with export`

## References

* `design.md#scope`
* [Portal manual](https://www.rct-power.com/en/power-storage/downloads?file=files%2FDownload-Bereich%2FDownload+Bereich+EN%2F8.2+RCT+Power+Portal%2FManual_RCT-Power-Portal_23V3EN_End-user.pdf), chapter 6
* Touches: `web/public/api/power.php`, `web/src/View/widgets/power.php`, `web/public/assets/widgets/power.js`, `features/power.feature`

## Work

* [ ] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [ ] Filling the slot changes the step "two areas will show Folgt in Kürze" in `features/shell.feature`: get approval for the new wording
* [ ] Pass raw numbers, not formatted strings, to `downloadCsv`
* [ ] Read API for a range of buckets
* [ ] Chart with series toggles (PV total, string A, string B, consumption, grid, battery, SoC, external), zoom, tooltip
* [ ] Export CSV and PNG; PDF through the browser print view

## Verification

* [ ] Times show in German local time, also on DST days
* [ ] A range over two days is refused
* [ ] Missing data shows as a gap, not zero
* [ ] The CSV holds the shown series and values
* [ ] All hooks and checks pass
