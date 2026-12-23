# cSolaR

Self-hosted portal for a home solar system with battery and car, replacing the discontinued RCT
Power Portal. Plain PHP and MariaDB on shared webspace; a Python collector at home sends the data.

Status: the website stores what senders deliver and has its pages (overview and reports) behind
household accounts, installable on phones; their content is not built yet. The collector sends the
current values; 5-minute history is not built yet.

## Ingest contract

Every sender posts JSON to `api/ingest.php` with its token in the `X-Api-Token` header. The body is
defined by [`contract/ingest.schema.json`](contract/ingest.schema.json), with examples in
[`contract/examples/`](contract/examples/); [`contract/invalid/`](contract/invalid/) holds bodies
it rejects.

```sh
curl -H "X-Api-Token: $TOKEN" -H "Content-Type: application/json" --data @contract/examples/buckets.json https://<host>/api/ingest.php
```

A payload is stored completely or not at all. Sending it again changes nothing, and an absent field
keeps its stored value. Every live value has its own time, that of the latest snapshot holding it;
an older snapshot only fills values that are not newer.

| Status | Meaning |
|---|---|
| 200 | stored |
| 400 | invalid, including an impossible date or a live time more than 5 minutes ahead |
| 401 | wrong or missing token |
| 405 | not a POST |
| 413 | body over 1 MiB |
| 500 | server or configuration problem; the reason's type is in the PHP error log |

A sender counts a delivery as stored only if the body is `{"status":"ok"}`.

## Collector

Runs at home and sends the current values of house and car every 30 s. It needs Python 3.11+, no
packages, and network access to Home Assistant (with the
[RCT Power integration](https://github.com/weltenwort/home-assistant-rct-power-integration)),
evcc and the website.

```sh
cp collector/config.example.toml collector/config.toml
chmod 600 collector/config.toml   # then fill it in
python3 -m collector.main         # from the repository root; Ctrl+C stops it
```

Another settings file can be given as the only argument. The host's clock must be NTP-synced
(`timedatectl` shows it): the website rejects times more than 5 minutes ahead and ignores older
snapshots.

- Only the total solar generation is sent, not the single strings and no external generator.
- A value that cannot be read is left out, never sent as 0. An unreachable source sends nothing of
  its own. A snapshot that does not reach the website is not sent again.
- The car's charge level is sent while it is plugged in; `charge_level = false` switches it off.
- A failing source or delivery is logged once, again if the reason changes, and when it works
  again.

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

## Install on a phone

Open the portal in the browser and log in. Without a connection it shows the browser's error page:
nothing is stored on the phone for offline use.

- Android (Chrome): menu, then "App installieren" (or "Zum Startbildschirm hinzufügen").
- iPhone and iPad (Safari): share button, then "Zum Home-Bildschirm".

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
| `pre-push` | any failure of all checks, browser tests included; needs the database |

Run all checks by hand with `.githooks/pre-push`; CI runs the same script plus dependency audits.
The database listens on `127.0.0.1:33060`, the browser tests use port 8765 (`CSOLAR_WEB_PORT`).

## Vendored files

The site is uploaded without a build step, so copies are committed:

- ECharts (Apache-2.0, with zrender and parts of d3, both BSD-3) and their licences in
  `web/public/assets/vendor/echarts/`. After a version bump in
  `package.json`, run `npm ci && npm run vendor:echarts`; a test fails until the copy matches.
- [Phosphor](https://phosphoricons.com) icons (MIT) in `web/public/assets/icons/`, only the used
  ones; `pylon.svg` is our own.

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
   replies and name the type of the app manifest.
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

[GPL-3.0-or-later](LICENSE). The gitmoji list in `third_party/gitmoji/` and the Phosphor icons are
MIT licensed, ECharts is Apache-2.0 licensed.
