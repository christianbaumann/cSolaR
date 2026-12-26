---
status: done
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

* [x] Get the Gherkin scenarios approved, then test first
* [x] Add `consumption_kwh` to the figures of each period (`api/stats.php`)
* [x] Add the tile "Verbraucht" last, spanning both columns
* [x] Update `README.md`

## Verification

* [x] Heute, Monat and Gesamt each show their consumption; Gesamt from the lifetime counter
* [x] Unknown consumption shows "–", not 0
* [x] The tile spans the full width below the four tiles; no sideways scrolling at 360px
* [x] `.githooks/pre-push` passes

## Notes

Verified by /verify: pre-push green, new and changed stats scenarios, layout and screenshots at 320 to 1280px, light and dark. No design deviations.
