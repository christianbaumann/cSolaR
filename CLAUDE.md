# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Setup, hooks, limits and server configuration: see `README.md`.

## Commands

No build step. Database tests and `pre-push` need `docker compose up -d --wait`
(the instance is shared by all worktrees; `docker compose down` only when no other one runs tests). `tests/python/test_publish.py`
also runs the site on Apache in Docker (`tests/hosting/`). `pre-push` skips a file state that passed
before (`README.md` "Development setup"); `CSOLAR_FULL=1` forces a run. A forced or `ci-local.sh`
run that does not succeed takes the pass back. `pre-push` takes its checkout's `gate.lock` itself:
push without `lockf`.

| Purpose | All | Single test |
|---|---|---|
| Everything, as CI does | `CSOLAR_FULL=1 .githooks/pre-push` | |
| The CI job itself, under `act` | `tools/ci-local.sh` (committed `HEAD`) | |
| pytest | `uv run pytest` | `uv run pytest tests/python/test_contract.py::test_schema_is_well_formed`, `-k rejected` |
| PHPUnit unit | `vendor/bin/phpunit` | `vendor/bin/phpunit --filter testReadsAValue` |
| PHPUnit database | `vendor/bin/phpunit --testsuite db` | add `--filter` |
| node:test | `node --test "tests/js/**/*.test.js"` | `node --test --test-name-pattern=<name> <file>` |
| Playwright | `npx bddgen && npx playwright test --pass-with-no-tests` | `npx playwright test -g "<scenario>"` after `npx bddgen` |

Lint: `uv run ruff check .`, `uv run ruff format --check .`, `vendor/bin/phpstan analyse`,
`npx eslint .`, `ccsh gate` (size, complexity, cycles).

## Architecture

Built: ingest, storage, login, the page shell, the live energy flow, the energy statistics, the power
and energy reports, the collector, the CSV history import (`tools/csv_import/`) and the gap fill from Home
Assistant statistics (`tools/gapfill/`, reuses both); the rest of this is the frame new code fits into.

- A Python collector at home reads Home Assistant (inverter) and evcc (car) and pushes to the
  website, which cannot reach the home network. It buffers 5-minute averages and days (SQLite)
  while offline; live values are never replayed. `collector/`: rules in `domain/`, I/O in
  `adapters/`, stdlib only; `deploy/` installs the systemd service.
- One write path for measurements: collector, CSV history import and gap fill all POST to `api/ingest.php` with
  `X-Api-Token`. `contract/ingest.schema.json` defines the body; change schema and
  `contract/examples/` together. Production validates in PHP (`web/src/Domain/Contract/`), not from
  the schema: change both, with one file in `contract/invalid/` per constraint.
- The second write path is `settings.php`: a form of the logged-in member with its form token,
  stored per account in `preferences`.
- Every page under `web/public/` starts with `Portal::open(...)->requireLogin()`, every read API with
  `->requireApiLogin()`; `tests/python/test_auth.py` requests each script without a session. Only
  `login.php`, `logout.php` and `api/ingest.php` are exempt. Accounts: `tools/create_user.php`.
- Upserts are idempotent: the same key overwrites only the fields present. Senders calculate the
  5-minute averages; the server only stores.
- Live values are one row per field in table `live` (car fields as `car.<name>`), value as JSON with
  its own time. No row means unknown; `0`, `false` and `[]` are values. `api/live.php` returns them
  with their age; what counts as stale is decided in `assets/widgets/flow-model.js`.
- Web: `web/public/` is the document root (pages, one PHP file per API endpoint). Domain, storage
  and auth live in `web/src/`, not reachable over HTTP. Hexagonal core, typed errors.
- Production has no Composer: `web/` is uploaded as is (`tools/deploy.sh`), into a sub-folder of
  the domain: `web/.htaccess` routes it to `public/`, so URLs and links stay relative. A rewrite rule
  in a deeper `.htaccess` would replace those of `web/.htaccess`. Classes under `cSolaR\` load through
  `web/src/bootstrap.php`; no runtime PHP dependencies. Target PHP 8.3 and MariaDB 10.11.
- Widget slots (`cSolaR\View\Page`): a widget `<name>` owns `web/src/View/widgets/<name>.php`
  (inside `<section id="widget-<name>">`), `web/public/assets/widgets/<name>.{js,css}` and its read
  API; leave layout and `app.{js,css}` alone. `#header-status` is free for a widget to fill.
- Flow layouts are found by folder scan, so a new one is new files only:
  `web/src/View/flow/<id>.php` returns a `FlowLayout` (German name, position, markup, usually of
  `FlowMarkup`), `web/public/assets/flow/<id>.js` exports `render(root, model)` (model of
  `widgets/flow-model.js`; `showNodes` of `widgets/flow-nodes.js` fills `FlowMarkup`), and
  `<id>.css` scopes every rule to `[data-layout='<id>']`. Shared looks stay in `widgets/flow.css`.
- Shared JS in `web/public/assets/lib/`: `api.js`, `format.js`, `chart.js`, `berlin-time.js`,
  `latest.js` (drops late answers), `flow-split.js` (estimate of which source supplies which
  consumer). Report widgets share `report.{js,css}` (`.report` card, series
  checkboxes, load states).
  Colour tokens and `.card` are in `app.css`; icons via `cSolaR\View\Icon`.
- Watts, kWh and UTC in storage; Europe/Berlin and German on screen; `days` are local dates.
  Grid negative = feed-in, battery negative = charging.
- Daily kWh come from `Domain/DayEnergy`, which also decides when a derived day is complete.

## Rules

- The settings file is `web/src/config.php` (read through `cSolaR\Settings`). No `Config.php` next
  to it: macOS ignores case.
- Site-specific facts live in `local/` (git-ignored). Never commit them, secrets or household data.
- Per slice: Gherkin scenarios approved by the user before code, then test first. No test retries.
- Browser scenarios are tagged `@web` (steps in `tests/e2e/steps`, login and navigation in
  `shared.js`). Untagged feature files run with pytest-bdd from `tests/python`. Playwright serves a
  copy of `web/` with its test database, so it needs the database too.
- Tests that need the database: `@db` on the feature (pytest), `tests/php/Db` (PHPUnit). `pre-commit`
  skips them. Each checkout and suite (pytest, PHPUnit, Playwright) has its own database
  (`README.md`); runs of the same suite in one checkout recreate the same tables, so run direct ones
  under its `gate.lock` (`.claude/rules/delivery-workflow.md`).
- Gitmoji commit subjects. One commit per slice including docs.
