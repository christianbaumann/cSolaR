# cSolaR

Self-hosted portal for a home solar system with battery and car, replacing the discontinued RCT
Power Portal. Plain PHP and MariaDB on shared webspace; a Python collector at home sends the data.

Status: the website stores what senders deliver and restricts its pages to household accounts;
the dashboard and the senders are not built yet.

## Ingest contract

Every sender posts JSON to `api/ingest.php` with its token in the `X-Api-Token` header. The body is
defined by [`contract/ingest.schema.json`](contract/ingest.schema.json), with examples in
[`contract/examples/`](contract/examples/); [`contract/invalid/`](contract/invalid/) holds bodies
it rejects.

```sh
curl -H "X-Api-Token: $TOKEN" -H "Content-Type: application/json" --data @contract/examples/buckets.json https://<host>/api/ingest.php
```

A payload is stored completely or not at all. Sending it again changes nothing, and an absent field
keeps its stored value. A live snapshot older than the stored one is ignored, separately for house
and car.

| Status | Meaning |
|---|---|
| 200 | stored |
| 400 | invalid, including an impossible date or a live time more than 5 minutes ahead |
| 401 | wrong or missing token |
| 405 | not a POST |
| 413 | body over 1 MiB |
| 500 | server or configuration problem; the reason's type is in the PHP error log |

A sender counts a delivery as stored only if the body is `{"status":"ok"}`.

## Accounts

Every household member sees the same data. A login lasts 90 days from the last use. After 10 failed
logins from one connection within 15 minutes, further tries from it are refused, also for other
household members who are not logged in.

Create an account, or set a new password for one, on your own computer (needs PHP 8.3+):

```sh
php tools/create_user.php anna
```

It asks for the password twice (12 characters or more, at most 72 bytes) and prints SQL to run in
phpMyAdmin. Names are stored lowercase and may hold `a-z`, `0-9`, `.`, `_` and `-`, at most 32.
A new password ends that user's logins. Remove a user, which also ends them, with:

```sql
DELETE FROM users WHERE name = 'anna';
```

## Development setup

Needs PHP 8.3+ with `pdo_mysql` and `php-cgi`, Composer, Node 22.19+, Java, [uv](https://docs.astral.sh/uv/) and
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

## Server setup

1. Upload `web/` and point the document root at `web/public`; `web/src` must not be reachable.
2. Apply the files in `web/sql/` in order to the database, for example in phpMyAdmin.
3. Copy `web/src/config.example.php` to `web/src/config.php` and fill it in. Without an
   `api_token` every request is refused. If the portal is served under a path such as `/solar/`,
   set `base_path` to it.
4. Upload the dot files in `web/public/` and `web/public/api/`. They keep PHP's own warnings out of
   replies.
5. Send a body larger than the host's `post_max_size` and expect status 413 with
   `{"error":"payload too large"}` only. With PHP as CGI or FPM these files act too late for this
   case: if a warning appears, set `display_startup_errors` off in the host's PHP settings.

```sh
head -c 9000000 /dev/zero | curl -i -H "X-Api-Token: $TOKEN" -H "Content-Type: application/json" \
  --data-binary @- https://<host>/api/ingest.php
```

The login cookie is only sent over HTTPS, so serve the portal over HTTPS. Then create the
[accounts](#accounts).

## License

[GPL-3.0-or-later](LICENSE). The gitmoji list in `third_party/gitmoji/` is MIT licensed.
