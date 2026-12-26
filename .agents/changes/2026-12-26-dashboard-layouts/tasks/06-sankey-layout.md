---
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

* [ ] Get the Gherkin scenarios approved, then test first
* [ ] Draw inline SVG bands from the split; no new dependency
* [ ] Keep small flows visible and labels apart
* [ ] Update `README.md`

## Verification

* [ ] Band widths are proportional to the power, above a visible minimum
* [ ] Each node shows its value, word and charge level; unknown values are "–"
* [ ] Offline or nothing flowing gives a readable picture without bands
* [ ] Selectable for phone and computer; light, dark, 320px: no overlap of labels
* [ ] `.githooks/pre-push` passes
