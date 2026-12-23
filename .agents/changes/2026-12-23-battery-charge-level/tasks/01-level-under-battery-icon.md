---
id: 01
status: done
dependencies: []
---

# Task 01: Show the battery level under its icon

The `%` of the house battery stands below the icon, inside the circle. Parallel to task 02.

## Outcome

On the overview, the battery icon is read first and its charge level stands under it, inside the
circle. The car's level stays where it is.

Commit subject, e.g. `💄 (flow): Show the battery level under its icon`

## References

* `../design.md#target`
* Files to touch (under the repo root):
  * `web/public/assets/widgets/flow.css`: battery `.flow-level` only
  * `features/flow.feature`: new scenario
  * `tests/e2e/steps/battery.js` (new, shared with task 02), `tests/e2e/steps/flow.js` (export `send`)

## Work

* [x] Add the approved scenario to `features/flow.feature` and see it fail

```gherkin
Scenario: The battery level stands under its icon
  Given the battery had just been at 62 %
  When Anna opens the overview
  Then the level at "Batterie" will stand under its icon, inside the circle
```

* [x] Add `Given the battery had just been at {int} %` to `tests/e2e/steps/battery.js`, sending
  `battery_soc` through `send`. Task 02 needs the same step: whoever merges second keeps one copy
* [x] Measure against the drawn `.flow-circle .icon path`, not the 32px SVG box (the level
  overlaps its empty lower edge)
* [x] Move the battery level to about 45px below the top of the node, with a selector that leaves
  the car's `.flow-level` and `.flow-level.dated` alone

## Verification

* [x] "62 %" is below the battery outline and inside the circle
* [x] The car level and its dated form are unchanged
* [x] Light and dark, 320px and 360px wide: no overlap or clipping, also with "100 %"
* [x] `.githooks/pre-push` passes

**Note:** Verified via `features/flow.feature`, `.githooks/pre-push` and screenshots (light/dark, 320px/360px, 62 %/100 %).
