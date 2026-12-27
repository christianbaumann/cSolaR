---
id: 02
status: done
dependencies: []
---

# Task 02: Give each checkout its own database and ports

**Outcome:** Database and browser tests of different checkouts, and of different suites, share no data or port; an `act` run leaves the local database running.

## References

* `design.md#one-database-per-worktree-and-suite`
* `design.md#act-runs-while-others-test`
* `design.md#interfaces`
* `design.md#to-solve-during-implementation`
* Touches: `tests/python/website.py`, `tests/python/hosting.py`, `tests/php/Db/`, `tests/db/grant.sql` (new), `playwright.config.js`, `tests/e2e/`, `docker-compose.yml`, `.github/workflows/ci.yml`, `tools/ci-local.sh`, `README.md`, `CLAUDE.md`
* Feature files: `features/test_isolation.feature` (new, untagged); existing `@db` and `@web` features must pass unchanged

## Work

* [x] Write the Gherkin scenarios and get the user's approval before code
* [x] Derive the database name in `website.py` and `tests/php/Db/config.php` from the checkout path and suite, and create the database when missing
* [x] Mark browser test runs as suite `e2e` in `playwright.config.js`, so that `serve.py`, `account.py` and `change.py` use that database; derive the web port there
* [x] Read `CSOLAR_DB_PORT` in Python and PHP
* [x] Add `tests/db/grant.sql`; load it from `docker-compose.yml` and in the CI job (the service has a random root password and no start script)
* [x] Give the `act` job its own database and web ports, and remove the stop and start of the local database from `ci-local.sh`. Check that `act` evaluates the port expression of the service
* [x] Test first; update the documents

## Verification

* [x] Python and PHP derive the same hash for one checkout; a test proves it
* [x] pytest, PHPUnit and Playwright run at the same time in one checkout, all green
* [x] Full `pre-push` runs in two checkouts at the same time are both green
* [x] `ci-local.sh` is green while the local database stays up and a local test run goes on
* [x] The GitHub job is green on the PR
* [x] Relevant repository tests and lints pass, `ccsh gate` included

**Notes:** Merged as `3258629`. Verified: three suites at once, two concurrent full `pre-push` runs,
`ci-local.sh` with the local database up, the grant on a fresh container. Deviation: inline grant
instead of `tests/db/grant.sql`. Until every checkout has this commit, `docker compose up` from an
older one recreates the database container without the grant and wipes its data.

For task 04: a job started with `&` without `set -m` ignores SIGINT; then
`test_the_program_delivers_and_ends_quietly_on_ctrl_c` times out and leaves a `collector.main`
process.

PR #4: the GitHub job and `ci-local.sh` were green.
