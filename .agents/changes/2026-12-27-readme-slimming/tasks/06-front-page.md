---
id: 6
dependencies:
- 1
- 2
- 3
- 4
- 5
---

# Task 6: README front page

Outcome: `README.md` is a short front page with screenshots; no text is duplicated or lost.

## References

* `design.md#target`
* `design.md#cut-behaviour-descriptions`
* `design.md#update-pointers`
* `design.md#fixed-link-targets`
* Writes `README.md`, `CLAUDE.md`, `docs/behaviour.md` (only if needed)
* Feature files (read only): `features/flow*.feature`, `battery.feature`, `stats.feature`, `power.feature`, `energy.feature`, `settings.feature`

## Work

* [ ] Check each behaviour fact (overview, colours, reports, settings) against screen and `features/`; uncovered ones go to `docs/behaviour.md`
* [ ] Rewrite `README.md` per the target outline; keep the order and urgency of the installation steps (gap fill within about 10 days); keep license notes
* [ ] Point `CLAUDE.md` at the new files
* [ ] Check all links and anchors in `README.md`, `CLAUDE.md`, `docs/`
* [ ] Commit only the paths above on `main` (gitmoji subject), push

## Verification

* [ ] `README.md` about 80 lines, four images render
* [ ] No broken link or anchor
* [ ] Every removed fact is in `docs/`, on screen or in `features/`
* [ ] No paragraph exists in two files
* [ ] No em-dashes or emojis in new text
* [ ] `pre-push` green
