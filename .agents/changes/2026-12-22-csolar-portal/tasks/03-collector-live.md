---
id: 03
dependencies:
- 01
---

# Task 03: Collector: live values

The website receives the current state of house and car.

## Outcome

Every 30 s the current inverter and car values reach the ingest endpoint in contract units and signs. If HA or evcc is unreachable, the collector logs it and keeps running.

Commit subject: `✨ (collector): Send current solar and car values every 30 s`

## References

* `design.md#data-sources`
* `design.md#interfaces`
* [RCT Power integration](https://github.com/weltenwort/home-assistant-rct-power-integration)
* [evcc state](https://docs.evcc.io/en/reference/state)
* Touches: `collector/domain/`, `collector/adapters/`, `collector/main.py`, `collector/config.example.toml`, `features/collector_live.feature`

## Work

* [ ] Needs from the user: HA long-lived token, HA entity list, one evcc `/api/state` sample; keep secrets out of git
* [ ] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [ ] Store anonymised HA and evcc responses as test fixtures
* [ ] Map both to the `live` payload behind ports; HA, evcc and HTTP adapters with timeouts
* [ ] Unplugged car: send `charging` false and the measured power, no `soc`; a setting switches `soc` off entirely
* [ ] An unavailable source sends none of its fields; send `live` in its own request and never replay it; the Pi clock must be NTP-synced

## Verification

* [ ] Output for the fixtures passes the schema
* [ ] Grid feed-in and battery charging come out negative, confirmed against one real reading
* [ ] With evcc down, house values are still sent and car values are absent
* [ ] An unreachable source or website does not stop the loop
* [ ] No token appears in any log
* [ ] All hooks and checks pass
