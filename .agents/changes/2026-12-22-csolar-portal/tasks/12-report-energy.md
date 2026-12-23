---
id: 12
dependencies:
- 02
- 07
---

# Task 12: Report: energy bars and export

A user can compare energy across periods.

## Outcome

For today, yesterday, week, month, year, last 7 days or total, the user sees energy bars with selectable values and exports them.

Commit subject: `✨ (reports): Chart energy per period with export`

## References

* `design.md#scope`
* [Portal manual](https://www.rct-power.com/en/power-storage/downloads?file=files%2FDownload-Bereich%2FDownload+Bereich+EN%2F8.2+RCT+Power+Portal%2FManual_RCT-Power-Portal_23V3EN_End-user.pdf), chapter 6
* Touches: `web/public/api/energy.php`, `web/src/View/widgets/energy.php`, `web/public/assets/widgets/energy.js`, `web/src/Domain/Period*`, `features/energy.feature`

## Work

* [ ] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [ ] Filling the slot changes the step "two areas will show Folgt in Kürze" in `features/shell.feature`: get approval for the new wording
* [ ] Pass raw numbers, not formatted strings, to `downloadCsv`
* [ ] Read API that sums daily energy per period, using the day reader from task 02
* [ ] Bar chart with toggles (generation, self-consumption, feed-in, consumption, external, grid draw); export CSV and PNG; PDF through print

## Verification

* [ ] Week, month and year boundaries are right
* [ ] An empty period shows an empty state
* [ ] Sums match the daily values
* [ ] The CSV holds the shown values
* [ ] All hooks and checks pass
