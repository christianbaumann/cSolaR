---
id: 13
status: done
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

* [-] Probe how far back the inverter log reaches (`rctclient`, read only, one-time) and what HA recorder and statistics still hold; report to the user
* [ ] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [ ] Convert to `buckets` and `days`; if only hourly values exist, repeat each mean over its 12 buckets
* [ ] Save payloads outside git; accept a date range so the rest can be fetched later

## Verification

* [ ] Payloads pass the schema
* [ ] The report lists source and resolution per day and every day with no data
* [ ] Daily kWh agree with HA day counters for sample days within a stated tolerance
* [ ] No inverter setting is written
* [ ] All hooks and checks pass

## Status (2026-12-23), pick up here

Probe (details and dates: git-ignored `local/site.md`; HA dumps in `local/gapfill/`):

- HA long-term statistics (hourly) cover the whole gap. HA raw and 5-minute statistics last about 10 days, so save them again until the collector runs.
- Daily kWh: use the daily change of the total counters. The maximum of the day counters can carry the previous day over.
- Consumption = consumer + external generator.
- Inverter log: depth unknown. History is only returned to a `WRITE` frame holding a timestamp. Waiting for the user's approval; without it, older parts stay hourly.
- Inverter clock appears about 2 h ahead (user to check).

Next:

1. Get the user's answer on the inverter log.
2. Three amigos (separate developer, analyst, tester subagents, one reaction round), user approves Gherkin in chat.
3. Implement, verify, merge; then task 14.

## Handover (whole change)

- Tasks 01 to 12 merged. 13 open (above), 14 todo (needs 08 and 13 verified on real systems).
- Added outside the task list, all merged: a time per live value, external generator in generation and consumption, publish fixes, `backlog.md`.
- `design.md` still says one timestamp for house and one for car; the server now keeps one per value.
- User to-dos: git-ignored `local/TODO-user.md`.
- Database and browser checks share `csolar_test`: take `.git/csolar-db.lock` (a directory) first.
