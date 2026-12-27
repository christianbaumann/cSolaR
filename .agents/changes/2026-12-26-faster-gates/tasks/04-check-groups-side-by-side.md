---
id: 04
status: in-progress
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

* [ ] Write the Gherkin scenarios and get the user's approval before code
* [ ] Run `ccsh gate` and the hosting image build first, then these groups at the same time: ruff + pytest, phpstan + PHPUnit, eslint + node:test, Playwright
* [ ] Collect the output per group and print it as a whole; keep the time limits
* [ ] Fail when any group fails, after all have ended; leave no process behind on interrupt
* [ ] Keep `pre-commit` unchanged
* [ ] Test first; update the documents

## Verification

* [ ] A failing group makes the push fail and its output is readable
* [ ] Two failing groups are both reported
* [ ] Five `pre-push` runs in a row are green; else Playwright runs alone after the other groups
* [ ] Wall time before and after is stated in the PR
* [ ] `ci-local.sh` is green
* [ ] Relevant repository tests and lints pass, `ccsh gate` included
