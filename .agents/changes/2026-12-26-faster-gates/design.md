---
datetime: 2026-12-26T16:58:42+0100
author: Christian Baumann
tags: [ci, testing, performance]
---

# Faster gates

Goal: less waiting for [`pre-push`](../../../.githooks/pre-push) and
[`tools/ci-local.sh`](../../../tools/ci-local.sh), with every check kept.

## Today

| Gate | Time | Slowest parts |
|---|---|---|
| `pre-push` | about 2 min | pytest 45 to 65 s, Playwright 45 to 65 s |
| `ci-local.sh` (`act`) | about 3.5 min | `pre-push` 107 to 130 s, Chromium install 55 to 60 s, other setup about 30 s |

Times come from earlier `act` and GitHub logs of 2026-12-26.

- One task causes three full `pre-push` runs: task branch, feature branch after fast-forward (same
  commit), `main` with task files (documents only).
- All sessions share one test database and one lock
  ([delivery workflow](../../rules/delivery-workflow.md)).
- `act` caches Node, Java, uv and the actions, not Chromium.

## Tasks

One feature branch and one PR, per the [delivery workflow](../../rules/delivery-workflow.md). Each
task starts with Gherkin scenarios in its own feature file, approved before code.

| Task | Removes | Needs |
|---|---|---|
| [01](tasks/01-skip-passed-states.md) skip file states that passed | repeated runs | |
| [02](tasks/02-own-database-and-ports.md) own database and ports per checkout | shared data and ports | |
| [03](tasks/03-prepared-act-image.md) prepared `act` image | setup time of `act` | |
| [04](tasks/04-check-groups-side-by-side.md) check groups side by side | time of one run | 02 |
| [05](tasks/05-lock-per-checkout.md) lock per checkout, taken by `pre-push` | waiting between sessions | 01, 02 |
| [06](tasks/06-drop-record-on-rerun.md) drop the record when a state is run again | a failed rerun staying "passed" | 01 |

## Interfaces

```text
.githooks/green.sh                 key, clean check, lookup, record (pre-push, ci-local.sh)
<git common dir>/green/<key>       one empty file per passed state
<git dir>/gate.lock                lock of one checkout, taken by pre-push
docker-compose.yml                 inline grant: test user on csolar_test_%
tools/ci-image/Dockerfile          runner image for act

database   csolar_test_<first 8 hex of sha1(checkout path)>_{pytest|phpunit|e2e}
web port   from the same hash; CSOLAR_WEB_PORT overrides
DB port    CSOLAR_DB_PORT, default 33060; act uses another
```

## Key Decisions

### Skip a file state that passed

- **Decision:** `pre-push` records a key for each green run and skips a key it knows.

  ```text
  key = hash of all committed files, without *.md and .agents/
  clean = no uncommitted or untracked files (same exclusions)
  if clean and key is recorded:  skip, and say so
  else:                          run all checks
                                 if green, clean before and after,
                                 and key unchanged: record key
  ```

- **Reason:** One rule covers the same commit pushed twice and a documents-only push. No test
  reads a document.
- **Trade-offs:** Changes the rule "There are no selective or benchmark runs". Images and licence
  files are not excluded: they are product files, and a test checks the licences.
- **As built:** The key is taken before the run, so a commit made during the run is not recorded
  as passed. A forced run or `ci-local.sh` run drops the record of the
  state first and writes it again only on success (task 06).

### Where keys are kept

- **Decision:** In `.git/green/` (git common directory), shared by all worktrees, no expiry.
  Tool versions are not part of the key. `CSOLAR_FULL=1` forces a full run.
- **Reason:** The feature branch must see what the task worktree tested.
- **Trade-offs:** After a PHP or Node upgrade, an old record still counts until forced.

### The PR gate always runs

- **Decision:** `tools/ci-local.sh` never skips. After a green run it records the key.
- **Reason:** It is the PR gate and runs on Linux. The record skips the documents push to `main`
  after a merge.
- **Trade-offs:** A run on an already tested state costs the full time.

### GitHub workflow keeps running fully

- **Decision:** No cache for keys on GitHub.
- **Reason:** A new runner has no records; GitHub is not the gate.
- **Trade-offs:** GitHub runs get no faster from slice 1.

### pre-push takes the lock, one per worktree

- **Decision:** The hook takes `gate.lock` in the worktree's git directory, only when it must run
  tests. Push without `lockf`. `act` runs keep the global `tests.lock`. Direct database and browser
  test runs use `gate.lock`. This comes last (task 05).
- **Reason:** A skipped push must not wait. With separate databases, only runs in the same checkout
  collide, and sessions share the main checkout.
- **Trade-offs:** A new file name, because a caller that still wraps `git push` in
  `lockf … tests.lock` would otherwise wait for itself. Rejected: lock in the hook before the
  databases are separate (the suites still share data then). Until task 05, a skipped push waits.
- **As built:** `perl` `flock` takes the lock on macOS and Linux, as Linux has no `lockf`. It
  blocks and is blocked by `lockf -k gate.lock`. Checks do not inherit it. A push that waited asks
  again whether the state has passed.

### One database per worktree and suite

- **Decision:** One MariaDB container. Database names `csolar_test_<hash of checkout path>_<suite>`
  for pytest, PHPUnit and Playwright. The browser test port comes from the same hash. A start script
  gives the test user rights on `csolar_test_%`.
- **As built:** The grant is inline in `docker-compose.yml`: a mounted file would have a path per
  worktree and recreate the shared container. CI grants in a PHP step with a known root password.
  The web port is 20000 + hash mod 10000; `act` uses 33061 and 8766.
- **Reason:** Sessions and suites can run at the same time.
- **Trade-offs:** Rejected: one container per worktree (Docker has 8 GB). Two checkouts could get
  the same port; unlikely.

### act runs while others test

- **Decision:** The `act` job gets its own database and web ports. `ci-local.sh` no longer stops
  the local database.
- **Reason:** Stopping it breaks the runs of other sessions.
- **Trade-offs:** [`ci.yml`](../../../.github/workflows/ci.yml) gets configurable ports, with
  today's values as default.

### Run checks side by side

- **Decision:**

  ```text
  first:     ccsh, hosting image
  parallel:  pytest (with ruff) | phpstan + phpunit | eslint + node:test | playwright
  ```

- **Reason:** The two slow suites, pytest and Playwright, overlap. Estimate: `pre-push` a little
  over 1 min.
- **Trade-offs:** More load. Output is collected per group. Rejected: `pytest-xdist` (a database
  per process, little gain).

### Parallel load must not cause flaky tests

- **Decision:** Accept slice 3 only after 5 green runs in a row. Else Playwright runs alone after
  the other groups.
- **Reason:** No test retries in this project.
- **Trade-offs:** Rejected: higher time limits, because they hide faults.
- **As built:** Five green runs in a row, so Playwright stays parallel. Back-to-back runs on a
  loaded machine went from about 300 s to 139 to 204 s; "a little over 1 min" was not reached, as
  Playwright alone took 2 to 4 min there.

### Prepared runner image for act

- **Decision:** A small Dockerfile on `catthehacker/ubuntu:act-latest` with Chromium, its system
  packages and `ccsh`. `ci-local.sh` builds it; a new Playwright version rebuilds it.
- **Reason:** Removes most of the 55 to 60 s Chromium install. Estimate: `act` about 1.5 min.
- **Trade-offs:** One more file to maintain. Rejected: a cache volume, which still installs the
  system packages on each run.
- **As built:** `act` installs Chromium without `--with-deps` (14.0 s against 2.3 s), and runs
  with `--pull=false`, so it also no longer refreshes `mariadb:10.11`. `ci-local.sh` needs Node
  on the host.

## To solve during implementation

- `lockf` exists on macOS only, and `pre-push` also runs on Linux (`act`, GitHub): use `flock`
  there or take no lock.
- The CI database service has no start script and a random root password: it needs another way to
  grant `csolar_test_%`.
- The database name and port are fixed today in `tests/python/website.py`,
  `tests/php/Db/config.php`, `playwright.config.js` and `ci.yml`.

## Documents to update

- [delivery workflow](../../rules/delivery-workflow.md): selective-run sentence, lock instructions.
- [README.md](../../../README.md) and [CLAUDE.md](../../../CLAUDE.md): skip rule, `CSOLAR_FULL`,
  databases, ports.
