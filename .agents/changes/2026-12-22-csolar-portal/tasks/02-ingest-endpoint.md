---
id: 02
dependencies:
- 01
---

# Task 02: Ingest endpoint and schema

The website stores measurements from any authorised sender.

## Outcome

A valid payload with the right token is stored; resending it changes nothing. Invalid or unauthorised requests store nothing. Daily energy is available even where only 5-min values exist.

Commit subject: `✨ (ingest): Store measurements sent to the website`

## References

* `design.md#interfaces`
* `design.md#transfer-to-the-website`
* `contract/`
* Touches: `web/public/api/ingest.php`, `web/src/Storage/`, `web/src/Domain/DayEnergy*`, `web/sql/01_measurements.sql`, `features/ingest.feature`

## Work

* [ ] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [ ] Create tables for live snapshot, 5-min buckets and days
* [ ] Validate token (constant-time), body size and schema; upsert with prepared statements; log rejected requests
* [ ] Provide a day-energy reader: stored value, else derived from buckets

## Verification

* [ ] Wrong or missing token gives 401 and stores nothing
* [ ] A schema violation gives 400 with no internal details
* [ ] Sending the same payload twice leaves the same rows
* [ ] A payload without `pv_a` keeps a stored `pv_a`
* [ ] A day without stored energy returns the sum of its buckets, also on both DST change days
* [ ] All hooks and checks pass
