# cSolaR

Setup, hooks, limits and ingest contract: see `README.md`.

## Layout

| Path | Content |
|---|---|
| `contract/` | ingest JSON schema and examples; change both together |
| `web/public/` | document root: pages and API endpoints |
| `web/src/` | domain, storage, auth; not reachable over HTTP |
| `collector/`, `tools/` | Python collector and one-time tools |
| `features/` | Gherkin scenarios |
| `tests/` | `python/` (pytest, pytest-bdd), `php/Unit`, `php/Db`, `js/*.test.js`, `e2e/steps` |

## Rules

- Production has no Composer or build step: `web/` is uploaded as is. Classes under `CSolar\` load
  through `web/src/bootstrap.php`; runtime PHP dependencies are not available.
- Server code targets PHP 8.3 and MariaDB 10.11.
- The settings file is `web/src/config.php` (read through `CSolar\Settings`). Do not add a
  `Config.php` next to it: macOS ignores case.
- Storage is watts and UTC; screen is Europe/Berlin and German.
- Site-specific facts live in `local/` (git-ignored). Never commit them, secrets or household data.
- Hexagonal core, typed errors, timeouts on anything that can hang.

## Process

- Per slice: Gherkin scenarios approved by the user before code, then test first.
- Browser scenarios are tagged `@web` (playwright-bdd, steps in `tests/e2e/steps`). Untagged
  feature files run with pytest-bdd from `tests/python`.
- No test retries. Lowest pyramid layer, one test per failure mode.
- Gitmoji commit subjects. One commit per slice including docs.

## Checks

`.githooks/pre-push` runs everything (needs `docker compose up -d --wait`). Single tools:
`uv run pytest`, `vendor/bin/phpunit`, `vendor/bin/phpstan analyse`, `npx eslint .`,
`ccsh gate`.
