---
id: 13
dependencies:
- 01
---

# Task 13: Gap fill from inverter log or HA

The measurements between the CSV history and the collector start are recovered.

## Outcome

The period between the last CSV day and the collector start is saved locally as contract payloads, at the best resolution still available.

Commit subject: `✨ (import): Recover measurements missing before the collector start`

## References

* `design.md#history`
* Touches: `tools/gapfill/`, `features/gapfill.feature`

## Work

* [ ] Probe how far back the inverter log reaches (`rctclient`, read only, one-time) and what HA recorder and statistics still hold; report to the user
* [ ] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [ ] Convert to `buckets` and `days`; if only hourly values exist, repeat each mean over its 12 buckets
* [ ] Save payloads outside git; accept a date range so the rest can be fetched later

## Verification

* [ ] Payloads pass the schema
* [ ] The report lists source and resolution per day and every day with no data
* [ ] Daily kWh agree with HA day counters for sample days within a stated tolerance
* [ ] No inverter setting is written
* [ ] All hooks and checks pass
