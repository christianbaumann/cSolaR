---
id: 02
dependencies: []
---

# Task 02: Show the consumption in the statistics

## Outcome

The overview shows "Verbraucht", the total consumption of the selected period, as a full-width tile
below the other four.

Commit subject, e.g. `✨ (stats): Show total consumption`

## References

* `../design.md#consumption-tile`
* Files:
  * `web/src/Domain/EnergyStats.php`: `figures`
  * `web/src/View/widgets/stats.php`
  * `web/public/assets/widgets/stats-model.js`, `stats.css`
  * `tests/php/Unit/EnergyStatsTest.php`, `tests/php/Db/EnergyStatsReaderTest.php`,
    `tests/js/stats-model.test.js`, `tests/e2e/steps/stats.js`
* Features: `features/stats.feature`

## Work

* [ ] Get the Gherkin scenarios approved, then test first
* [ ] Add `consumption_kwh` to the figures of each period (`api/stats.php`)
* [ ] Add the tile "Verbraucht" last, spanning both columns
* [ ] Update `README.md`

## Verification

* [ ] Heute, Monat and Gesamt each show their consumption; Gesamt from the lifetime counter
* [ ] Unknown consumption shows "–", not 0
* [ ] The tile spans the full width below the four tiles; no sideways scrolling at 360px
* [ ] `.githooks/pre-push` passes
