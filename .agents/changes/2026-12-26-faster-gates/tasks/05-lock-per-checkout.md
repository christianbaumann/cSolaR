---
id: 05
status: in-progress
dependencies:
- 01
- 02
---

# Task 05: Let pre-push take a lock per checkout

**Outcome:** Pushes and test runs of different checkouts no longer wait for each other, and a skipped push waits for nothing.

## References

* `design.md#pre-push-takes-the-lock-one-per-worktree`
* `design.md#to-solve-during-implementation`
* Touches: `.githooks/pre-push`, `.claude/rules/delivery-workflow.md` (Gates), `CLAUDE.md`, `README.md`
* Feature files: `features/gate_lock.feature` (new, untagged)

## Work

* [ ] Write the Gherkin scenarios and get the user's approval before code
* [ ] Let `pre-push` take `gate.lock` of its git directory, only when it runs checks
* [ ] `lockf` does not exist on Linux, where `act` and GitHub run the hook: use `flock` there or no lock
* [ ] Change the rules: push without `lockf`; direct database and browser runs use `gate.lock`; no more `tests.lock` outside `ci-local.sh`
* [ ] State in the rules that branches without this change still use `csolar_test` and port 8765 and need the old lock
* [ ] Test first; update the documents

## Verification

* [ ] Two pushes in different checkouts run at the same time
* [ ] A second run in the same checkout waits
* [ ] A skipped push returns while the lock is held
* [ ] A push still wrapped in the old `lockf … tests.lock` ends
* [ ] `ci-local.sh` and the GitHub job are green
* [ ] Relevant repository tests and lints pass, `ccsh gate` included
