---
id: 01
status: in-progress
dependencies: []
---

# Task 01: Skip file states that already passed

**Outcome:** A push of a file state that already passed every check, or that differs from one only in documents, runs no checks and says so.

## References

* `design.md#skip-a-file-state-that-passed`
* `design.md#where-keys-are-kept`
* `design.md#the-pr-gate-always-runs`
* Touches: `.githooks/green.sh` (new), `.githooks/pre-push`, `tools/ci-local.sh`, `.claude/rules/delivery-workflow.md` (selective-run sentence), `README.md`, `CLAUDE.md`
* Feature files: `features/gate_skip.feature` (new, untagged), with its steps in `tests/python/`
* `tests/python/test_pre_commit.py`: pattern for hook tests with a temporary repository and fake checks

## Work

* [ ] Write the Gherkin scenarios and get the user's approval before code
* [ ] Add `.githooks/green.sh`: key from the committed files without `*.md` and `.agents/`; clean check with the same exclusions, untracked files included; lookup and record under `green/` in the git common directory
* [ ] Make `pre-push` skip a known key of a clean tree, else run all checks and record only when green and still clean
* [ ] `CSOLAR_FULL=1` forces a run
* [ ] Make `tools/ci-local.sh` always run, and record the key of the tested `HEAD` in the real repository after a green run
* [ ] Test first; update the documents

## Verification

* [ ] A second run on the same commit runs no check and says why
* [ ] A commit that changes only `*.md` or `.agents/` is skipped; one that changes any other file runs
* [ ] Uncommitted or untracked product files: all checks run, nothing is recorded
* [ ] A red run records nothing
* [ ] A key recorded in one worktree counts in another
* [ ] A skipped push needs neither the database nor Docker
* [ ] `ci-local.sh` runs fully on a recorded state
* [ ] Relevant repository tests and lints pass, `ccsh gate` included
