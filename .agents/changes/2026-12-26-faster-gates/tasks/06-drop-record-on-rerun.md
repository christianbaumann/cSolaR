---
id: 06
status: in-progress
dependencies:
- 01
---

# Task 06: Drop the pass record when a state is run again

**Outcome:** A state whose forced run or `ci-local.sh` run did not succeed is checked again on the next push.

## References

* `design.md#where-keys-are-kept`
* Touches: `.githooks/green.sh`, `.githooks/pre-push`, `tools/ci-local.sh`, `features/gate_skip.feature`, `tests/python/test_gate_skip.py`, `README.md`

## Work

* [ ] Add the approved scenario: "Given a commit passed, and a forced run of it failed, when pushed again, all checks run", and the same for a failed `ci-local.sh` run
* [ ] Delete the record before the checks of a forced run (`CSOLAR_FULL=1`) and before the job of `ci-local.sh`; write it again only on success, so an interrupted run leaves none
* [ ] Test first; update the documents

## Verification

* [ ] A push after a red or interrupted forced run runs every check
* [ ] A push after a red `ci-local.sh` run runs every check
* [ ] A green forced run is recorded again
* [ ] Relevant repository tests and lints pass, `ccsh gate` included
