---
status: done
id: 04
dependencies:
- 03
---

# Task 04: Offer the bus layout

## Outcome

"Sammelschiene" can be chosen: solar and grid above a bus line, house, battery and car below.

Commit subject, e.g. `✨ (flow): Add the bus layout`

## References

* `../design.md#target`, `../prototype/dashboard-drafts.html` (D)
* Files: new `web/src/View/flow/bus.php`, `web/public/assets/flow/bus.{js,css}`,
  `tests/e2e/steps/bus.js`
* Features: new `features/flow_bus.feature`

## Work

* [x] Get the Gherkin scenarios approved, then test first
* [x] Build the layout with all values, words, levels, stale, offline and fault states
* [x] Update `README.md`

## Verification

* [x] Selectable for phone and computer
* [x] Dots run towards the bus from sources and away from it to consumers
* [x] No dots when offline, stale, faulty or below the deadband
* [x] Light, dark, reduced motion, 320px: no overlap or clipping
* [x] `.githooks/pre-push` passes

## Notes

Verified by /verify: pre-push green, scenarios, all four layouts render, screenshots at 320, 360 and desktop. The overlap step now lives in tests/e2e/steps/flow.js. No design deviations. Open (pre-existing in the other layouts): at 360px and wider, value and word boxes intersect in ring, star and direct, without visible collision; only 320px is tested.
