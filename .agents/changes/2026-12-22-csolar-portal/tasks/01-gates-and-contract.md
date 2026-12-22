---
id: 01
status: done
dependencies: []
---

# Task 01: Gates and ingest contract

Every later task starts from a checked repository and a fixed payload format.

## Outcome

A commit or push that breaks lint, tests, limits or the gitmoji rule is rejected. Senders and server share one machine-checked payload definition.

Commit subject: `👷 Enforce quality gates and define the ingest contract`

## References

* `design.md#interfaces`
* `design.md#quality-gate`
* Model: `cbView` repository, `.githooks/`, `.github/`
* Touches: `.githooks/`, `.github/`, `.codecharta.yml`, `.gitignore`, `.editorconfig`, `composer.json`, `pyproject.toml`, `package.json`, `contract/`, `web/src/bootstrap.php`, `web/src/config.example.php`, `docker-compose.yml`, `README.md`, `CLAUDE.md`, `LICENSE`

## Work

* [ ] Add `commit-msg` (vendored gitmoji list), path-aware `pre-commit`, `pre-push` hooks
* [ ] Set up Ruff, pytest, pytest-bdd, PHPStan, PHPUnit, ESLint, `node --test`, Playwright with playwright-bdd
* [ ] Check that `ccsh gate` measures PHP and Python; if not, set the limits in the linters
* [ ] Add CI workflow and grouped Dependabot config with dependency audit
* [ ] Write `contract/ingest.schema.json` and examples for `live`, `buckets`, `days`, including car, status and lifetime counters
* [ ] Add config loading and database connection in `web/src/`, MariaDB 10.11 for local tests
* [ ] Add `LICENSE` with the GPL-3.0 text
* [ ] Write `README.md` and `CLAUDE.md` (under 100 lines)

## Verification

* [ ] A commit without gitmoji is rejected
* [ ] A function over the limit is rejected, shown once for PHP and once for Python
* [ ] Every example payload passes the schema; a payload with a wrong unit type fails
* [ ] CI is green on a clean checkout
* [ ] All hooks and checks pass
