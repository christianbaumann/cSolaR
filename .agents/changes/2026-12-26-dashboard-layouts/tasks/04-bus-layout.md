---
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

* [ ] Get the Gherkin scenarios approved, then test first
* [ ] Build the layout with all values, words, levels, stale, offline and fault states
* [ ] Update `README.md`

## Verification

* [ ] Selectable for phone and computer
* [ ] Dots run towards the bus from sources and away from it to consumers
* [ ] No dots when offline, stale, faulty or below the deadband
* [ ] Light, dark, reduced motion, 320px: no overlap or clipping
* [ ] `.githooks/pre-push` passes
