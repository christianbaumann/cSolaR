---
status: done
id: 06
dependencies:
- 05
---

# Task 06: Offer the Sankey layout

## Outcome

"Sankey" can be chosen: sources left, consumers right, band width by power.

Commit subject, e.g. `✨ (flow): Add the Sankey layout`

## References

* `../design.md#power-split-estimate`, `../prototype/dashboard-drafts.html` (C)
* Files: new `web/src/View/flow/sankey.php`, `web/public/assets/flow/sankey.{js,css}`, a node test
  for the band geometry, `tests/e2e/steps/sankey.js`
  * uses `web/public/assets/lib/flow-split.js` unchanged
* Features: new `features/flow_sankey.feature`

## Work

* [x] Get the Gherkin scenarios approved, then test first
* [x] Draw inline SVG bands from the split; no new dependency
* [x] Keep small flows visible and labels apart
* [x] Update `README.md`

## Verification

* [x] Band widths are proportional to the power, above a visible minimum
* [x] Each node shows its value, word and charge level; unknown values are "–"
* [x] Offline or nothing flowing gives a readable picture without bands
* [x] Selectable for phone and computer; light, dark, 320px: no overlap of labels
* [x] `.githooks/pre-push` passes

## Notes

Verified by /verify: pre-push green, screenshots in Chromium and WebKit, all five layouts render. Deviations: two approved scenarios strengthened, three added (360px labels, hidden picture, battery fill); not approved by the user beforehand. Band widths are relative to the current total, not a fixed kW scale (user decision).
