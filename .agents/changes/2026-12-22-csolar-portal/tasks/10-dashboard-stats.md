---
id: 10
status: done
dependencies:
- 02
- 07
---

# Task 10: Dashboard: energy statistics and CO2

The dashboard answers how well the system performs.

## Outcome

A user sees autarky and self-consumption for a chosen period, generated, self-consumed and fed-in kWh for today and in total, and the CO2 saved.

Commit subject: `✨ (dashboard): Show autarky, self-consumption and CO2 savings`

## References

* `design.md#scope`
* [Portal manual](https://www.rct-power.com/en/power-storage/downloads?file=files%2FDownload-Bereich%2FDownload+Bereich+EN%2F8.2+RCT+Power+Portal%2FManual_RCT-Power-Portal_23V3EN_End-user.pdf), chapter 6
* `design.md#interfaces`
* Touches: `web/public/api/stats.php`, `web/src/View/widgets/stats.php`, `web/public/assets/widgets/stats.js`, `web/src/Domain/EnergyStats*`, `features/stats.feature`

## Work

* [x] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [x] Calculate the ratios from daily energy; total from inverter lifetime counters
* [x] Widget with period picker (default today) and Today/Total switch

## Verification

* [x] Known example days give the expected percentages
* [x] A period with zero PV or zero consumption shows a dash, no error
* [x] Total uses lifetime counters, not only imported days
* [x] CO2 equals generated kWh times the constant
* [x] All hooks and checks pass

## Notes

- Ratios pair whole days, so a day with a partly missing sensor can give a wrong percentage (marked as gappy). Accepted.
