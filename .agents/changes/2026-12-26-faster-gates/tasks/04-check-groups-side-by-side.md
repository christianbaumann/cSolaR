---
id: 04
status: done
dependencies:
- 02
---

# Task 04: Run the check groups side by side

**Outcome:** One `pre-push` run takes about as long as its slowest check group.

## References

* `design.md#run-checks-side-by-side`
* `design.md#parallel-load-must-not-cause-flaky-tests`
* Touches: `.githooks/pre-push`, `.githooks/checks.sh`, `README.md`
* Feature files: `features/gate_parallel.feature` (new, untagged)

## Work

* [x] Write the Gherkin scenarios and get the user's approval before code
* [x] Run `ccsh gate` and the hosting image build first, then these groups at the same time: ruff + pytest, phpstan + PHPUnit, eslint + node:test, Playwright
* [x] Collect the output per group and print it as a whole; keep the time limits
* [x] Fail when any group fails, after all have ended; leave no process behind on interrupt
* [x] Keep `pre-commit` unchanged
* [x] Test first; update the documents

## Verification

* [x] A failing group makes the push fail and its output is readable
* [x] Two failing groups are both reported
* [x] Five `pre-push` runs in a row are green; else Playwright runs alone after the other groups
* [x] Wall time before and after is stated in the PR
* [x] `ci-local.sh` is green
* [x] Relevant repository tests and lints pass, `ccsh gate` included

**Notes:** Merged as `f1cabd3`. Five green `pre-push` runs in a row (139 to 226 s); `ci-local.sh`
green in 248 s. Back to back, old against new: 300/204, 299/139, 315/153 s, under load.

PR #4: the GitHub job and `ci-local.sh` were green.
