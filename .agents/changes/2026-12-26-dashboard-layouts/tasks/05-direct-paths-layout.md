---
status: done
id: 05
dependencies:
- 03
---

# Task 05: Offer the direct paths layout

## Outcome

"Direkte Wege" can be chosen: dots run from each source to its consumers, split by a fixed estimate.

Commit subject, e.g. `✨ (flow): Add the direct paths layout`

## References

* `../design.md#power-split-estimate`, `../prototype/dashboard-drafts.html` (B)
* Files: new `web/public/assets/lib/flow-split.js`, `web/src/View/flow/direct.php`,
  `web/public/assets/flow/direct.{js,css}`, `tests/js/flow-split.test.js`,
  `tests/e2e/steps/direct.js`
  * `web/public/assets/widgets/flow-model.js`, `tests/js/flow-model.test.js`: nodes also give watts
* Features: new `features/flow_direct.feature`

## Work

* [x] Get the Gherkin scenarios approved, then test first
* [x] `flow-split.js`: pure function from node watts to source-consumer paths with watts
* [x] Draw a path for every possible pair, including grid to battery
* [x] Update `README.md`, naming the paths as an estimate

## Verification

* [x] Split follows the order in the design; per node, paths add up to its value within rounding
* [x] Grid charging and battery feed-in are drawn
* [x] Unknown or stale values give no path, never a path from an assumed 0
* [x] Selectable for phone and computer; light, dark, reduced motion, 320px
* [x] `.githooks/pre-push` passes

## Notes

Verified by /verify: pre-push green, all 10 paths, unknown and stale cases, screenshots. Deviation: two approved scenarios got grid and battery Given lines. Open: numbers cover parts of the paths (user decision); 'Old values give no path' does not really test staleness; no browser scenario for grid or battery to car.
