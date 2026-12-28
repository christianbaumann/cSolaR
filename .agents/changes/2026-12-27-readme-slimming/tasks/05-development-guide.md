---
id: 5
dependencies: []
---

# Task 5: Development guide

Outcome: A contributor finds setup, checks, ingest contract, limits and vendored files in `docs/development.md`.

## References

* `design.md#tighten-moved-text`
* `design.md#fixed-link-targets`
* Writes `docs/development.md`
* Source: `README.md` sections Development setup, Ingest contract, Limits, Vendored files
* Feature files (read only): `features/ingest.feature`

## Work

* [ ] Move the four sections, tighten wording, keep facts and commands
* [ ] Adjust links to the fixed targets and relative paths (`../`, e.g. `contract/`, `.codecharta.yml`, `tests/hosting/`)
* [ ] Commit only the paths above on `main` (gitmoji subject), push

## Verification

* [ ] Every fact and command of the four README sections is present
* [ ] Code blocks unchanged
* [ ] `README.md` untouched
* [ ] `pre-push` green
