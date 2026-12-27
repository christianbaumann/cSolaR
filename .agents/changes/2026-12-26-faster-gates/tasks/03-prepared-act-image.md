---
id: 03
status: done
dependencies: []
---

# Task 03: Run act on a prepared runner image

**Outcome:** `tools/ci-local.sh` no longer downloads Chromium or installs `ccsh` on each run.

## References

* `design.md#prepared-runner-image-for-act`
* Touches: `tools/ci-image/Dockerfile` (new), `tools/ci-local.sh`, `.github/workflows/ci.yml` (the `ccsh` install step), `README.md`
* Feature files: `features/ci_image.feature` (new, untagged)

## Work

* [x] Write the Gherkin scenarios and get the user's approval before code
* [x] Add the Dockerfile on `catthehacker/ubuntu:act-latest` with Chromium, its system packages and `ccsh` 2.5.0
* [x] Build it in `ci-local.sh` with the Playwright version of `package-lock.json`, and run `act` with it without pulling
* [x] Skip the `ccsh` install in `ci.yml` when the command exists
* [x] Test first; update the documents

## Verification

* [x] A second `ci-local.sh` run downloads no browser
* [x] A changed Playwright version in `package-lock.json` rebuilds the image
* [x] The `ccsh` version of the image and of `ci.yml` cannot differ unnoticed
* [x] Step times before and after are stated in the PR
* [x] `ci-local.sh` is green
* [x] Relevant repository tests and lints pass, `ccsh gate` included

**Notes:** Merged as `998c10b`. One real `ci-local.sh` run green after the rebase. For the PR:

| Step | Before | After |
|---|---|---|
| Install ccsh | 6.5 s | 0.08 to 0.25 s |
| Install Chromium | 92.3 s | 0.4 to 1.1 s |

The whole `act` job still took about 4 min 20 s under load, against the estimate of 1.5 min.

PR #4: the GitHub job and `ci-local.sh` were green.
