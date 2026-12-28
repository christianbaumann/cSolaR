---
id: 2
dependencies: []
---

# Task 2: Setup guide

Outcome: An operator can set up, publish and use the portal from `docs/setup.md` alone.

## References

* `design.md#tighten-moved-text`
* `design.md#fixed-link-targets`
* Writes `docs/setup.md`
* Source: `README.md` sections Server setup, Publish, Accounts, Install on a phone
* Feature files (read only): `features/deploy.feature`, `login.feature`, `shell.feature`

## Work

* [ ] Move the four sections, tighten wording, keep facts and commands
* [ ] Adjust links to the fixed targets and relative paths (`../`)
* [ ] Commit only the paths above on `main` (gitmoji subject), push

## Verification

* [ ] Every fact and command of the four README sections is present
* [ ] Code blocks unchanged
* [ ] `README.md` untouched
* [ ] `pre-push` green
