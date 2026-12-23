---
id: 04
status: done
dependencies:
- 03
---

# Task 04: Collector: 5-min values, buffer, service

No measurement is lost while the website or internet is down.

## Outcome

The collector keeps 5-min averages and daily energy, delivers them after an outage, and starts again after a reboot of the Pi.

Commit subject: `✨ (collector): Keep 5-min history through outages`

## References

* `design.md#interfaces`
* Touches: `collector/domain/buckets.py`, `collector/buffer.py`, `collector/main.py`, `collector/deploy/`, `features/collector_history.feature`, `README.md`

## Work

* [x] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [x] Average snapshots into 5-min buckets and build `days` entries from HA day counters
* [x] Buffer unsent buckets and days in SQLite; resend oldest first in limited batches
* [x] Add systemd unit and install script for the evcc Pi
* [x] After midnight resend the previous day's final value, also after an outage, since a stored day wins over the buckets
* [x] Keep batches within the server limits; retry on network errors, 401 and 5xx; set a batch rejected with 400 or 413 aside instead of deleting it

## Verification

* [x] Averages are right for a full, a partial and an empty interval
* [x] After a simulated outage every bucket arrives exactly once in storage terms
* [x] Buffered data survives a restart
* [x] A rejected payload (400) does not block the queue and is logged
* [x] All hooks and checks pass
