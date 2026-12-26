---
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

* [ ] Get the Gherkin scenarios approved, then test first
* [ ] Define the tokens of the colour table in `app.css` for light and dark, including `--car`
* [ ] Give each series in `power-model.js` and `energy-model.js` its token; extend `TOKENS`
* [ ] Fill the areas to zero in `power-chart.js`, charge level stays a dashed line
* [ ] Update the colour comment at the top of `app.css` and `README.md`

## Verification

* [ ] Each series, its checkbox underline and its flow dot have the colour of the table
* [ ] Power series are areas from zero; feed-in and charging lie below it; gaps stay gaps
* [ ] Light and dark: every series is readable
* [ ] A theme change recolours the drawn charts
* [ ] `.githooks/pre-push` passes
