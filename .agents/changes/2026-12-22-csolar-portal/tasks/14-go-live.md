---
id: 14
dependencies:
- 04
- 05
- 08
- 13
---

# Task 14: Go live with real data

The portal holds the full history and receives new data.

## Outcome

The production site shows continuous data from the first CSV day to now, apart from documented holes, and the collector runs on the evcc Pi.

Commit subject: `📝 Document installation and data loading`

## References

* `design.md#architecture`
* Touches: `README.md`

## Work

* [ ] Install the collector on the evcc Pi
* [ ] Upload the CSV history and the gap payloads; fetch the remaining days up to collector start
* [ ] Document the steps and the manual checks

## Verification

* [ ] Stored days match the import and gap reports
* [ ] Three sample days match the source CSVs
* [ ] After a Pi reboot new values arrive without action
* [ ] All hooks and checks pass
