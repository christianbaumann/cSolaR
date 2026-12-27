---
id: 05
status: done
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

* [x] Write the Gherkin scenarios and get the user's approval before code
* [x] Let `pre-push` take `gate.lock` of its git directory, only when it runs checks
* [x] `lockf` does not exist on Linux, where `act` and GitHub run the hook: use `flock` there or no lock
* [x] Change the rules: push without `lockf`; direct database and browser runs use `gate.lock`; no more `tests.lock` outside `ci-local.sh`
* [x] State in the rules that branches without this change still use `csolar_test` and port 8765 and need the old lock
* [x] Test first; update the documents

## Verification

* [x] Two pushes in different checkouts run at the same time
* [x] A second run in the same checkout waits
* [x] A skipped push returns while the lock is held
* [x] A push still wrapped in the old `lockf … tests.lock` ends
* [x] `ci-local.sh` and the GitHub job are green
* [x] Relevant repository tests and lints pass, `ccsh gate` included

**Notes:** Merged as `fcff850`. `/verify`: two concurrent full pushes green, interrupts release the
lock, `lockf` and the hook block each other; `ci-local.sh` green. The GitHub job is open until the PR.
Residual: all checkouts build the image tag `csolar-hosting`, now possibly at once; a commit made in
a checkout while its push waits is tested but not pushed.

PR #4: the GitHub job and `ci-local.sh` were green.
