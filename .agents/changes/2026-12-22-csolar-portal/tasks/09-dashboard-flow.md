---
id: 09
dependencies:
- 02
- 07
---

# Task 09: Dashboard: live energy flow and status

The dashboard answers what happens right now.

## Outcome

A user sees current PV, house, grid, battery and car power with flow direction and battery charge, updated without reload, and can tell when values are stale or a fault is present.

Commit subject: `✨ (dashboard): Show live energy flow including the car`

## References

* `design.md#scope`
* [Portal manual](https://www.rct-power.com/en/power-storage/downloads?file=files%2FDownload-Bereich%2FDownload+Bereich+EN%2F8.2+RCT+Power+Portal%2FManual_RCT-Power-Portal_23V3EN_End-user.pdf), chapter 6
* Touches: `web/public/api/live.php`, `web/src/View/widgets/flow.php`, `web/public/assets/widgets/flow.js`, `features/flow.feature`

## Work

* [ ] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [ ] Read API for the live snapshot
* [ ] Flow graphic with status lines (production, consumption, grid, battery, car) and Online/Offline/Error

## Verification

* [ ] Feed-in and import, charging and discharging show opposite directions
* [ ] Data older than the offline threshold shows Offline
* [ ] Without car data the car shows as unknown, the rest works
* [ ] A new snapshot appears within 30 s
* [ ] All hooks and checks pass
