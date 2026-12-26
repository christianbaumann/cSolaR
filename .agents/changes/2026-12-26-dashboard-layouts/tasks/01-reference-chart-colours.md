---
status: done
id: 01
dependencies: []
---

# Task 01: Draw the charts in the reference colours

## Outcome

"Leistung" and "Energie" use the reference portal's colours, "Leistung" with filled areas. Flow dots
and ratio bars match the charts.

Commit subject, e.g. `💄 Draw charts in the reference colours`

## References

* `../design.md#colours`, `../design.md#chart-style`, `../design.md#car-colour`
* Files:
  * `web/public/assets/app.css`: colour tokens
  * `web/public/assets/lib/chart.js`: `TOKENS`
  * `web/public/assets/widgets/power-model.js`, `power-chart.js`, `energy-model.js`
  * `web/public/assets/widgets/flow.css`: only the `--car` definition (task 03 restructures the rest)
  * `tests/js/power-chart.test.js`, `tests/js/energy-model.test.js`
* Features: `features/power.feature`, `features/energy.feature`

## Work

* [x] Get the Gherkin scenarios approved, then test first
* [x] Define the tokens of the colour table in `app.css` for light and dark, including `--car`
* [x] Give each series in `power-model.js` and `energy-model.js` its token; extend `TOKENS`
* [x] Fill the areas to zero in `power-chart.js`, charge level stays a dashed line
* [x] Update the colour comment at the top of `app.css` and `README.md`

## Verification

* [x] Each series, its checkbox underline and its flow dot have the colour of the table
* [x] Power series are areas from zero; feed-in and charging lie below it; gaps stay gaps
* [x] Light and dark: every series is readable
* [x] A theme change recolours the drawn charts
* [x] `.githooks/pre-push` passes

## Notes

Verified by /verify: pre-push green, seeded light and dark screenshots, areas below zero and gaps checked by pixel. No design deviations. Pale bar colours have low contrast on white, as the design prescribes.
