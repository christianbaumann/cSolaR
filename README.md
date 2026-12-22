# cSolaR

Self-hosted portal for a home solar system with battery and car, replacing the discontinued RCT
Power Portal. Plain PHP and MariaDB on shared webspace; a Python collector at home sends the data.

Status: quality gates and the ingest contract exist; the portal itself is not built yet.

## Ingest contract

Every sender posts JSON to `api/ingest.php` with its token in the `X-Api-Token` header. The body is
defined by [`contract/ingest.schema.json`](contract/ingest.schema.json), with examples in
[`contract/examples/`](contract/examples/).

## Development setup

Needs PHP 8.3+ with `pdo_mysql`, Composer, Node 22.19+, Java, [uv](https://docs.astral.sh/uv/) and
Docker.

```sh
composer install
npm ci
uv sync
npx playwright install chromium
npm install --global codecharta-analysis@2.5.0
git config core.hooksPath .githooks
docker compose up -d --wait
```

The last but one command activates the hooks, once per clone:

| Hook | Rejects |
|---|---|
| `commit-msg` | subjects without a [gitmoji](https://gitmoji.dev) |
| `pre-commit` | lint, fast test and limit failures, for the kinds of files staged |
| `pre-push` | any failure of all checks; needs the database |

Run all checks by hand with `.githooks/pre-push`; CI runs the same script plus dependency audits.
The database listens on `127.0.0.1:33060`, the browser tests use port 8765 (`CSOLAR_WEB_PORT`).

## Limits

Set in [`.codecharta.yml`](.codecharta.yml): 400 lines per file, 10 lines per function,
complexity 10, 4 parameters, no dependency cycles.

## Server configuration

Copy `web/src/config.example.php` to `web/src/config.php` on the server and fill it in.

## License

[GPL-3.0-or-later](LICENSE). The gitmoji list in `third_party/gitmoji/` is MIT licensed.
