---
id: 02
status: done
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

* [x] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [x] Create tables for live snapshot, 5-min buckets and days
* [x] Validate token (constant-time), body size and schema; upsert with prepared statements; log rejected requests
* [x] Provide a day-energy reader: stored value, else derived from buckets

## Verification

* [x] Wrong or missing token gives 401 and stores nothing
* [x] A schema violation gives 400 with no internal details
* [x] Sending the same payload twice leaves the same rows
* [x] A payload without `pv_a` keeps a stored `pv_a`
* [x] A day without stored energy returns the sum of its buckets, also on both DST change days
* [x] All hooks and checks pass
