---
id: 04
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

* [ ] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [ ] Average snapshots into 5-min buckets and build `days` entries from HA day counters
* [ ] Buffer unsent buckets and days in SQLite; resend oldest first in limited batches
* [ ] Add systemd unit and install script for the evcc Pi
* [ ] After midnight resend the previous day's final value, also after an outage, since a stored day wins over the buckets
* [ ] Keep batches within the server limits; retry on network errors, 401 and 5xx; set a batch rejected with 400 or 413 aside instead of deleting it

## Verification

* [ ] Averages are right for a full, a partial and an empty interval
* [ ] After a simulated outage every bucket arrives exactly once in storage terms
* [ ] Buffered data survives a restart
* [ ] A rejected payload (400) does not block the queue and is logged
* [ ] All hooks and checks pass
