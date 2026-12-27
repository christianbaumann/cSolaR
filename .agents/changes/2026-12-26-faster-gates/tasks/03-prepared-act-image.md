---
id: 03
status: in-progress
dependencies: []
---

# Task 03: Run act on a prepared runner image

**Outcome:** `tools/ci-local.sh` no longer downloads Chromium or installs `ccsh` on each run.

## References

* `design.md#prepared-runner-image-for-act`
* Touches: `tools/ci-image/Dockerfile` (new), `tools/ci-local.sh`, `.github/workflows/ci.yml` (the `ccsh` install step), `README.md`
* Feature files: `features/ci_image.feature` (new, untagged)

## Work

* [ ] Write the Gherkin scenarios and get the user's approval before code
* [ ] Add the Dockerfile on `catthehacker/ubuntu:act-latest` with Chromium, its system packages and `ccsh` 2.5.0
* [ ] Build it in `ci-local.sh` with the Playwright version of `package-lock.json`, and run `act` with it without pulling
* [ ] Skip the `ccsh` install in `ci.yml` when the command exists
* [ ] Test first; update the documents

## Verification

* [ ] A second `ci-local.sh` run downloads no browser
* [ ] A changed Playwright version in `package-lock.json` rebuilds the image
* [ ] The `ccsh` version of the image and of `ci.yml` cannot differ unnoticed
* [ ] Step times before and after are stated in the PR
* [ ] `ci-local.sh` is green
* [ ] Relevant repository tests and lints pass, `ccsh gate` included
