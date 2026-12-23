---
id: 02
dependencies: []
---

# Task 02: Fill the battery icon to its charge level

The battery icon shows the actual charge. Parallel to task 01.

## Outcome

The fill width of the battery icon equals the charge level. An unknown charge shows an empty
outline, an old one a grey fill. Fill takes the text colour.

Commit subject, e.g. `✨ (flow): Fill the battery icon to its charge level`

## References

* `../design.md#interface`
* `../design.md#icon-with-exact-fill`
* `../prototype/battery-drafts.html` (variant A)
* Files to touch:
  * `web/public/assets/icons/battery-medium.svg` renamed to `battery.svg`
  * `web/src/View/widgets/flow.php`
  * `web/public/assets/widgets/{flow-model.js,flow.js,flow.css}`
  * `tests/js/flow-model.test.js`
  * `features/battery.feature` (new), `tests/e2e/steps/battery.js` (shared with task 01),
    `tests/e2e/steps/flow.js` (export `send`)
  * `README.md`

## Work

* [ ] Add `features/battery.feature` (`@web @db`, same Background as `flow.feature`) with the
  approved scenarios and see them fail

```gherkin
Scenario: The icon is filled to the charge level
  Given the battery had just been at 40 %
  When Anna opens the overview
  Then the battery icon will be filled to 40 %

Scenario: An unknown charge leaves the icon empty
  Given the house had just sent 900 W of solar power
  When Anna opens the overview
  Then the battery icon will be empty

Scenario: An old charge level is grey
  Given the battery had been at 40 % 3 minutes ago
  When Anna opens the overview
  Then the battery icon will be grey
```

* [ ] Steps in `tests/e2e/steps/battery.js`; `the battery had just been at {int} %` is shared with
  task 01 (keep one copy)
* [ ] Unit tests first: `flowModel` returns `nodes.battery.charge` (0 to 100, `null` if unknown)
* [ ] Replace the icon by the outline plus `rect.flow-fill` and `rect.flow-ghost` as in the interface
* [ ] `flow.js` sets `--charge-width` and the `stale` class on the battery icon
* [ ] Style fill, grey state and hidden ghost in `flow.css`
* [ ] README: the icon shows the charge; the Phosphor battery icon is modified

## Verification

* [ ] 40 % gives a fill width of 67.2 (of 168); 0 % none; 1 % at least 8; 100 % all 168
* [ ] Unknown charge: empty outline, no `%`
* [ ] Old charge: fill and `%` grey
* [ ] Safari shows the fill at the right width; if CSS `width` on `rect` fails, use
  `transform: scaleX` and note it for task 03
* [ ] No reference to `battery-medium` remains
* [ ] `.githooks/pre-push` passes
