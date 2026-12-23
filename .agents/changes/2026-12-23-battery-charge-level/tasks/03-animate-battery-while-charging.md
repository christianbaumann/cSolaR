---
id: 03
dependencies:
- 02
---

# Task 03: Animate the battery icon while charging

A charging battery is visible on the icon itself.

## Outcome

While the battery charges, a translucent layer grows from the charge level to full and fades,
repeating. The icon stands still while discharging, idle, offline, with an old level, or when the
device asks for reduced motion.

Commit subject, e.g. `💫 (flow): Animate the battery icon while charging`

## References

* `../design.md#animation-while-charging-only`
* `../design.md#interface`
* `../prototype/battery-drafts.html` (`ghost-up` keyframes)
* Files to touch:
  * `web/public/assets/widgets/flow.css`
  * `features/battery.feature`, `tests/e2e/steps/battery.js`
  * `README.md` if it describes the icon

## Work

* [ ] Add the approved scenarios to `features/battery.feature` and see the moving case fail

```gherkin
Scenario Outline: The icon moves only while the battery charges
  Given the battery had just been at 40 %
  And the house had just sent <power> W of battery power
  When Anna opens the overview
  Then the battery icon <movement>

  Examples:
    | power | movement         |
    | -600  | will be moving   |
    | 500   | will stand still |
    | 12    | will stand still |

Scenario: Reduced motion stops the icon
  Given Anna had asked her device for reduced motion
  And the battery had just been at 40 %
  And the house had just sent -600 W of battery power
  When Anna opens the overview
  Then the battery icon will stand still
```

* [ ] Animate `.flow-ghost` in `flow.css` only, 1.6s, selected by
  `.flow-link[data-node='battery'][data-flow='out'] + .flow-node`
* [ ] No animation when the icon is `.stale` (power can be fresh while the level is old)
* [ ] Respect `prefers-reduced-motion`

## Verification

* [ ] The layer grows from the level to full only while "Laden" is shown
* [ ] Still while discharging, below 50 W, offline, fault, old level and reduced motion
* [ ] The real level stays readable during the animation
* [ ] Checked in Safari
* [ ] `.githooks/pre-push` passes
