# cSolaR

Self-hosted portal for a home solar system with battery and car, replacing the discontinued RCT
Power Portal. Plain PHP and MariaDB on shared webspace; a Python collector at home sends the data.

Status: the website stores what senders deliver and has its pages (overview and reports) behind
household accounts, installable on phones. The overview shows the live energy flow and the energy
statistics, the reports the power and energy charts. The collector sends the current values,
5-minute averages and daily energy. The history of the former portal can be imported from CSV exports,
and the time between it and the collector start from Home Assistant's statistics.

## Installation

From nothing to a portal with data, in this order:

1. [Server setup](#server-setup): web host, database, upload, settings and accounts.
2. [Collector](#collector) at home. New data arrives from then on.
3. [History import](#history-import), if you have CSV exports of the former portal.
4. [Gap fill](#gap-fill) for the time between the export and the collector start. Do it soon: Home
   Assistant keeps 5-minute statistics only about 10 days.
5. [Check with real data](#check-with-real-data).

## Overview page

Solar, house, grid, battery and car with their power, the direction of the flow and the charge
levels, read anew every 15 s.

- "Online" with the time of the latest values from the house; "Störung" while the inverter reports
  a fault; "Offline" once those values are older than 2 minutes.
- Old values turn grey. Dots move only while "Online" and from 50 W on; the paths of "Direkte
  Wege" and the bands of "Sankey" likewise disappear during a fault.
- "Haus" is the consumption without the car, which is charged through it.
- The battery icon is filled to its charge level: grey if that is old, an empty outline if unknown.
- While the battery charges, a pale layer on the icon grows from that level to full. It stands
  still if the level is old or unknown, or if the device asks for reduced motion.
- An unplugged car keeps its last charge level, shown with the time it was read.
- The picture has one of these layouts, chosen under [Einstellungen](#settings): "Stern" (default;
  solar above the house, grid left, battery right, car below), "Ring" (car above, solar left,
  grid right, battery below, joined by a ring), "Direkte Wege" (solar and grid above, battery
  and car below, house at the bottom; dots from each source to its consumers, no path crosses a
  number), "Sammelschiene" (solar and grid above a bus line, house, battery and car below; the
  dots run to the bus from a source and away from it to a consumer) or "Sankey" (sources left,
  consumers right, joined by bands as wide as their power).
- The paths of "Direkte Wege" and the bands of "Sankey" are an estimate, since only the totals are
  measured: solar supplies house and car, then the battery, then the grid; battery and grid cover
  the rest. A path or band appears from 50 W on. Without current values for solar, house, battery
  and grid there are none.
- In "Sankey", a discharging battery and a grid draw stand left with solar, otherwise right. A
  device without flow keeps its value and charge level, without a band. Small bands are drawn
  wider than their share, so that they stay visible.

Autarky, self-consumption, generated and self-consumed energy, grid draw, feed-in and the total
consumption (car included), read anew every 5 min, for one of:

- "Heute": from today's 5-minute averages, dated by the newest one ("Stand").
- "Monat": the calendar month including today. A finished day counts with its recorded daily
  values, else with those derived from its intervals.
- "Gesamt": the inverter's lifetime counters.

Autarky is the part of the consumption not drawn from the grid, self-consumption the part of the
generation not fed in; a ratio counts only days that know both values. "–" means unknown. "Daten
lückenhaft" (today and month) means that a day since the first record has no data or less than 95 %
of its intervals; today, the last 10 minutes do not count.

## Colours

Each series has one colour, for its chart line or bar, the line under its checkbox and, for a
device, the dots of the energy flow and the bars and bands of "Sankey" (a band has the colour of
its consumer):

- Power: generation red, house consumption grey, grid cyan, battery green, charge level purple.
  The car's dots are orange.
- Energy bars: generation light red, self-consumption yellow, feed-in green, consumption grey,
  grid draw light blue. The statistics' ratio bars are green (autarky) and yellow
  (self-consumption).

In the dark theme, house consumption and charge level are lighter.

## Power report

5-minute averages of generation, house consumption, grid, battery and its charge level, for one day
or two (the chosen day and the one before), in German time. The power values are areas filled from
zero, the charge level is a dashed line.

- Grid: positive is draw, negative feed-in. Battery: positive is discharging, negative charging.
- A missing interval is a gap, not zero.
- The checkboxes below the chart choose its series.
- Zoom with a pinch, or Ctrl and the mouse wheel. No automatic reload.

## Energy report

Bars of generation, self-consumption, feed-in, consumption and grid draw in kWh, with their sums,
for "Heute", "Gestern", "Woche" (Monday to Sunday), "Monat", "Jahr", "Letzte 7 Tage" (including
today) or "Gesamt".

- One bar per day; per month for "Jahr", per year for "Gesamt" (the sum of the recorded days, not
  the inverter's lifetime counters). "Woche", "Monat" and "Jahr" browse back to the first record.
- A finished day counts with its recorded daily values, else with those derived from its
  intervals; today always with its intervals.
- Sums add up the unrounded values and round once, so they can differ slightly from the total of
  the shown bars.
- Self-consumption is generation less feed-in per day, unknown if either is unknown.
- A shaded slot, with a pale, dashed bar, has missing data as described for the statistics:
  "Daten lückenhaft", for month and year bars the number of days.
- The checkboxes below the chart choose its series and the sums, listed below them.

## Settings

"Einstellungen" sets the layout of the flow picture, one for the phone and one for the computer. A
window narrower than 720 pixels (45rem) counts as a phone. The choice belongs to the account, so it
applies on every device; other accounts keep their own.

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
an older snapshot only fills values that are not newer. A live time ahead of the website's clock is
stored as the website's time.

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

Runs at home. Every 30 s it sends the current values of house and car, and it keeps the history
until the website has stored it. It needs Python 3.11+, no packages, and network access to Home
Assistant (with the
[RCT Power integration](https://github.com/weltenwort/home-assistant-rct-power-integration)),
evcc and the website. In Home Assistant, create a long-lived access token (profile, Security),
preferably for a user of its own without administrator rights.

### Install as a service

On a Raspberry Pi or another Linux with systemd (247 or newer), from a copy of this repository (the
`collector/` folder is enough, for example copied with `scp -r collector user@pi:` from a fresh
clone, as a used one can hold `config.toml` with its tokens and `buffer.sqlite3`):

```sh
sudo collector/deploy/install.sh
sudo nano /etc/csolar/config.toml   # fill it in, first install only
sudo systemctl restart csolar-collector
journalctl -u csolar-collector -f
```

`token` of `[website]` is the website's `api_token`; if evcc runs on the same host, its `url` is
`http://localhost:7070`. The log names every sensor not found in Home Assistant, and the portal's
overview shows "Online" once values arrive.

The script copies the collector to `/opt/csolar` and can be run again after a new version; it never
overwrites the settings. The service starts at boot once the clock is synchronised, restarts after
a failure and keeps its buffer in `/var/lib/csolar/`.

### Run by hand

```sh
cp collector/config.example.toml collector/config.toml
chmod 600 collector/config.toml   # then fill it in
python3 -m collector.main         # from the repository root; Ctrl+C stops it
```

Another settings file can be given as the only argument; the buffer is kept next to it. The host's
clock must be NTP-synced (`timedatectl` shows it): the website rejects times more than 5 minutes
ahead and ignores older snapshots.

### What is sent

- Current values every 30 s. A snapshot that does not reach the website is not sent again.
- For each 5-minute interval (UTC) the average of its readings: solar, AC, consumption, grid,
  battery and its charge level. An interval without readings is not sent.
- For each finished day (Europe/Berlin) the inverter's daily solar, feed-in, consumption and grid
  draw, after 00:10: the largest counter read from 21:00 on. Unless every counter was also
  read from 23:50 on, Home Assistant's history is used too. It keeps about 10 days; older
  days, and days it recorded nothing for, are derived from the intervals by the website.
- Solar is the total of strings A and B and the external generator (S0 meter), for current values,
  intervals, days and the lifetime total. The single sources are not sent.
- Consumption is the inverter's consumption plus the external generator, for the same values: the
  inverter counts only its own output and the grid, not what the S0 meter feeds into the house.
- If a part of solar or consumption cannot be read, that value is left out, so all external
  generator sensors must exist in Home Assistant.
- A value that cannot be read is left out, never sent as 0. An unreachable source sends nothing of
  its own.
- A car for which evcc's reply has no `connected` or `charging` is sent as not connected or not
  charging. If that persists with a car plugged in, look for charger errors in evcc's log.
- The car's charge level is sent while it is plugged in; `charge_level = false` switches it off.
- A failing source or delivery is logged once, again if the reason changes, and when it works
  again.

Intervals and days wait in `buffer.sqlite3` while the website does not answer with
`{"status":"ok"}`, and are sent oldest first, at most one day of intervals per 30 s.

### Refused rows

An interval or day the website answers with 400 or 413 is logged, kept in the buffer and not sent
again. After the cause is fixed, queue all of them again:

```sh
sudo python3 -c 'import sqlite3; db = sqlite3.connect("/var/lib/csolar/buffer.sqlite3"); db.execute("UPDATE outbox SET refused = 0"); db.commit()'
```

## History import

Loads the CSV exports of the former portal into the website, once, from your own computer. It needs
Python 3.11+ and no packages. Run it from the repository root on the folder holding the files:

```sh
python3 -m tools.csv_import.main path/to/csv --dry-run local/dry-run   # writes the payloads only
python3 -m tools.csv_import.main path/to/csv                           # sends them
```

Sending reads `url` and `token` of `[website]` from `collector/config.toml`, or from the file given
with `--config`; nothing else of it is needed. The dry run needs no settings, and its folder must be
outside the repository or under `local/`, since the payloads hold household data.

Both runs report the days covered and missing, and how many rows share their time.

- What a file holds is decided by its header, and dates come from its rows, never from its name.
- Power is converted from kW to W, Berlin time to UTC. An empty cell stays unknown.
- External power is stored as such; the solar total of the export already includes it.
- Of several rows for one time, the power export (`Leistung-*`) wins, then a file named after the
  row's date, then the last file name; within a file the last row.
- An unknown header or an unreadable row stops the import before anything is sent.
- A refused or unconfirmed request stops it and names the dates. Running it again is safe.

## Gap fill

Recovers the measurements between the last CSV day and the collector start from saved Home
Assistant statistics and the inverter's own 5-minute log. It reads files only, needs Python 3.11+
and no packages.

```sh
python3 -m tools.gapfill.main local/gapfill/ha_stats_*.json --log local/gapfill/rct_log_dump.jsonl \
  --to 2026-12-28T13:00:00Z          # writes only
python3 -m tools.gapfill.main local/gapfill/ha_stats_*.json --log local/gapfill/rct_log_dump.jsonl \
  --to 2026-12-28T13:00:00Z --send   # and sends
```

- A dump is `{"hour": {...}, "5minute": {...}}`, each the `result` of Home Assistant's WebSocket
  command `recorder/statistics_during_period` for that `period`, with the units unchanged (W, %,
  Wh). Both keys are needed, an empty `{}` is allowed. Of several dumps the later file wins. Home
  Assistant keeps 5-minute statistics about 10 days, hourly ones for good. There is no script for
  saving them: send the command with any WebSocket client, after authenticating with a token.

  ```json
  {"id": 1, "type": "recorder/statistics_during_period", "period": "hour",
   "start_time": "2026-11-01T22:00:00Z", "types": ["mean", "state"],
   "statistic_ids": ["sensor.rct_power_storage_grid_power"]}
  ```

  `start_time` is one hour before the first day's midnight, for its counters. `statistic_ids` are
  `sensor.rct_power_storage_` plus `all_generators_power`, `external_generator_s0_power`,
  `inverter_ac_power`, `consumer_power`, `grid_power`, `battery_power`, `battery_state_of_charge`,
  `all_generators_energy_production_total`, `external_energy_production_total`,
  `grid_energy_production_absolute_total`, `consumer_energy_consumption_total` and
  `grid_energy_consumption_total`. Only these names are read, not those of
  `[home_assistant.entities]`.
- `--log` is optional and adds the inverter's log: one reply per line,
  `{"series": "logger.minutes_<name>_log_ts", "entries": [[stamp, value]]}` for the names `ea`,
  `eb`, `eext`, `eac`, `eload`, `egrid_load`, `egrid_feed`, `ebat` and `soc`; other lines need a
  `series` and no `entries`. A stamp ends its 5 minutes on a clock 7320 s ahead of UTC, so an
  interval is 0.6 of the entry stamped 7500 s after its start plus 0.4 of the next one, and needs
  both. That offset was measured in winter: the log is ignored for summer time.
- `--to` is required: the first interval the collector stored, in UTC with `Z`; before the gap is
  first sent, `SELECT MIN(time) FROM buckets WHERE time >= '2026-11-02'` in phpMyAdmin shows it.
  Nothing from then on is written. `--from` is the first Berlin date: give the day after your last
  CSV day (the default, 2026-11-02, is that of the original installation), and use it in the query
  too.
- Payloads go to `local/gapfill/payloads/`, or the folder of `--output` (outside the repository or
  under `local/`). `--send` uses `--config` as the [history import](#history-import) does.
- Per field, the log wins over the hourly mean, which is repeated over its 12 intervals, and Home
  Assistant's 5-minute mean wins over both. A value that is unknown, or a negative consumption, is
  left out; a negative one from the log keeps the hourly value.
- Daily energy is the rise of the total counters from midnight to midnight. A field is left out if
  its counter fell, read 0 at the start of the day or is missing at either midnight. The intervals
  are written even then, and the website derives the missing kWh from them; the report says so and
  marks feed-in and grid draw from hourly means as unreliable. The day of `--to` gets intervals only.
- A run that finds nothing to write fails and leaves earlier payloads alone.
- The report has one line per day: resolution (hourly, 5-minute, log, mixed), hours covered and what is
  missing; then the days with no data. A daily value marked unreliable is one the website will
  derive from hourly means.

## Check with real data

Once the collector runs, against Home Assistant or the inverter:

- Signs: while feeding in, the overview shows "Einspeisung" at the grid and the power report a
  negative grid value; while the battery charges, "Laden" and a negative battery value.
- Total generation: "Solar" is `all_generators_power` plus `external_generator_s0_power`. Make sure
  that the first does not include the external generator already, or it counts twice.
- Day counters: in Home Assistant's history, sensors such as
  `sensor.rct_power_storage_grid_energy_production_day` reset at midnight German time. If they reset
  at another time, set the inverter's clock, but only after saving its log for the
  [gap fill](#gap-fill), whose `--log` assumes a fixed clock offset.
- The next day after 00:10: generation, feed-in, consumption and grid draw of "Gestern" in the
  energy report match the inverter's daily values, generation and consumption including the
  external generator.
- Outage: cut the internet connection for 15 minutes, keeping the home network up, or nothing can
  be measured. Afterwards the power report has no gap.
- Restart: after `sudo reboot` of the collector's host, the overview shows "Online" again without
  any action.

After the [history import](#history-import) and the [gap fill](#gap-fill):

- In phpMyAdmin, rows before the gap's first day match the import report: `days` has `daily days`
  rows, `buckets` has `rows` - `duplicate rows` - `daily days`. `buckets.time` is UTC, so German
  midnight of a winter day is 23:00 the day before. Replace both dates with your gap's first day:

  ```sql
  SELECT COUNT(*) FROM days WHERE date < '2026-11-02';
  SELECT COUNT(*) FROM buckets WHERE time < '2026-11-01 23:00:00';
  ```

- In the power report, the days that a report names as missing or without data are gaps, and the
  days of the gap fill cover the hours its report lists.
- For three sample days, the power report matches the rows of the CSV files.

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
A new password ends that user's logins. Remove a user and their settings, which also ends their logins, with:

```sql
DELETE FROM users WHERE name = 'anna';
DELETE FROM preferences WHERE user = 'anna';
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
| `pre-push` | any failure of all checks, browser tests included; needs the database and Docker |

`pre-push` runs nothing when the checked-out files passed before, and says so. A state is the
committed files without `*.md` and `.agents/`; uncommitted or untracked files besides those force a
run. Passed states are kept in `.git/green/`, shared by all worktrees, without expiry. Tool versions
and git-ignored files are not part of a state: after an upgrade, force a run with `CSOLAR_FULL=1`.
A forced run and `tools/ci-local.sh` first drop the pass of the committed files, also with
uncommitted work, and only a green run records it again: after a red or interrupted one, the next
push runs every check. A forced `pre-push` with uncommitted work records nothing, even when green.

`pre-push` runs `ccsh gate` and the hosting image build first, then four groups side by side: ruff
and pytest, PHPStan and PHPUnit, ESLint and node:test, and Playwright. Each group's output is printed
as a whole, in that order, so the push is silent until the Python group has ended. A failing group
fails the push after all have ended. Ctrl-C is handed on to the groups; whatever is still running
after 20 seconds is killed.

A `pre-push` that runs checks takes `gate.lock` in the git directory of its worktree, so a second run
in the same checkout waits, while other checkouts go on. A skipped push takes no lock. Run database
and browser tests by hand under the same lock (on macOS), but not the hook, which would wait for
itself:
`lockf -k "$(git rev-parse --path-format=absolute --git-dir)/gate.lock" <command>`.

Run all checks by hand with `CSOLAR_FULL=1 .githooks/pre-push`; CI runs the same script plus
dependency audits.
`tools/ci-local.sh` runs that CI job on this computer with [act](https://github.com/nektos/act), on
the committed `HEAD`; the job has ports of its own, so the local database stays up. It always runs,
and only a green run counts for `pre-push`. The job runs on
the image of [`tools/ci-image/`](tools/ci-image/Dockerfile), `act`'s image plus Chromium and `ccsh`.
The script builds it, and Docker's cache reuses it until the Playwright version in
`package-lock.json` or the `ccsh` version in `ci.yml` changes. It does not refresh `act`'s image or
the database image: `docker pull catthehacker/ubuntu:act-latest` and `docker pull mariadb:10.11` do.

One MariaDB container serves all checkouts on `127.0.0.1:33060` (`CSOLAR_DB_PORT` tells the tests
another port). Each checkout and suite has its own database, created when missing:
`csolar_test_<first 8 hex of sha1(checkout path)>_{pytest|phpunit|e2e}`. The browser tests use a port
between 20000 and 29999 from the same hash; `CSOLAR_WEB_PORT` overrides it. Databases of removed
checkouts go away when the container is recreated.
The hosting tests run the published site on Apache and PHP in Docker
([`tests/hosting/`](tests/hosting/)), which reaches that database through the Docker host.

## Vendored files

The site is uploaded without a build step, so copies are committed:

- ECharts (Apache-2.0, with zrender and parts of d3, both BSD-3) and their licences in
  `web/public/assets/vendor/echarts/`. After a version bump in
  `package.json`, run `npm ci && npm run vendor:echarts`; a test fails until the copy matches.
- [Phosphor](https://phosphoricons.com) icons (MIT) in `web/public/assets/icons/`, only the used
  ones; `pylon.svg` is our own, `battery.svg` is their battery with its bars replaced
  by a fill for the charge level.

## Limits

Set in [`.codecharta.yml`](.codecharta.yml): 400 lines per file, 10 lines per function,
complexity 10, 4 parameters, no dependency cycles.

## Server setup

Once, on a shared web host with Apache (`.htaccess` allowed), PHP 8.3 and MariaDB. The portal is a
folder of an existing domain, here `https://<host>/cSolaR/`; the rest of the domain stays as it is.

In the host's control panel:

1. Enable a Let's Encrypt certificate for the domain.
2. Set PHP 8.3. A domain-wide setting also affects the existing website. Note the shown PHP and
   MariaDB versions.
3. Create a database.
4. In the folder of the domain, create the folder `cSolaR`. Create an FTP user restricted to
   `cSolaR` (`DEPLOY_TARGET=.`) or to the folder of the domain (`DEPLOY_TARGET=cSolaR`).
5. Apply the files in `web/sql/` in order to the database in phpMyAdmin. Apply new ones after an
   update in the same way, before publishing it: without `03_preferences.sql` the overview and
   "Einstellungen" fail.

On your computer:

1. Fill in the [publish settings](#publish) and publish.
2. Copy `web/src/config.example.php` to a file outside the repository, fill in the database, a long
   random `api_token` (`openssl rand -hex 32`) and `'base_path' => '/cSolaR/'`, and upload it once
   by hand, over FTPS, as `src/config.php` in `cSolaR`. Without an `api_token` every delivery is
   refused.
3. Create the [accounts](#accounts).
4. For the [collector](#collector) and the imports, set `url = "https://<host>/cSolaR/api/ingest.php"`
   and `token` to the `api_token`. The URL must be `https`: unencrypted deliveries are refused.

Then check on the host:

- `https://<host>/cSolaR/` shows the login page, `http://` redirects to it, and the existing website
  still works.
- `src/config.php` and `public/login.php` below `/cSolaR/` are refused.
- A wrong password is logged with your public address in the PHP error log (switch logging on if
  the host has it off). If it is the address of a proxy of the host, one visitor's failed logins
  block everyone.
- A body larger than the host's `post_max_size` gets status 413 with
  `{"error":"payload too large"}` only. With PHP as CGI or FPM the files in `web/public/api/` act
  too late for this case: if a warning appears, set `display_startup_errors` off in the host's PHP
  settings.

```sh
head -c 9000000 /dev/zero | curl -i -H "X-Api-Token: $TOKEN" -H "Content-Type: application/json" \
  --data-binary @- https://<host>/cSolaR/api/ingest.php
```

## Publish

```sh
tools/deploy.sh
```

Uploads every committed file of `web/.htaccess`, `web/public/` and `web/src/` by FTPS with the
system `curl`; it needs a POSIX shell and `git`. It does not upload `web/sql/` or `config.php`,
and it deletes nothing: remove files you deleted from the repository on the host by hand.

It stops before connecting if `web/` has uncommitted or untracked files, a file name holds more
than letters, digits and `. _ -`, or a setting is missing,
and it uploads nothing without TLS, with an untrusted certificate, without the target folder or,
with `DEPLOY_TARGET=.`, into a folder that holds an `index.*` file (another website).
After a failed upload the site may be incomplete: run it again.

Settings, git-ignored:

```sh
mkdir -p local
printf 'DEPLOY_HOST=ftp.example.org\nDEPLOY_TARGET=cSolaR\n' > local/deploy.env
(umask 077 && touch local/deploy.netrc)   # only you can read it
nano local/deploy.netrc
```

`local/deploy.netrc` holds one line; do not pass the password on a command line:

```
machine ftp.example.org login USER password PASSWORD
```

`USER` is the FTP login the host assigns, not necessarily the label you chose for the account.

`DEPLOY_HOST` must be a name in the host's FTP certificate. `DEPLOY_TARGET` is the portal's folder
as seen by the FTP user:

| FTP user restricted to | `DEPLOY_TARGET` |
|---|---|
| `cSolaR`, so the login starts in it | `.` |
| the folder of the domain | `cSolaR` |

`/` and an empty value are not accepted.

If the script does not work with your host, for example fails on large files, upload with an FTP
client over FTPS: `web/.htaccess`, `web/public/` and `web/src/` into the portal's folder, including
the files starting with a dot (`.htaccess`, `.user.ini`), which some clients hide. Never replace the
host's `src/config.php`. Delete removed files on the host by hand here too.

## License

[GPL-3.0-or-later](LICENSE). The gitmoji list in `third_party/gitmoji/` and the Phosphor icons are
MIT licensed, ECharts is Apache-2.0 licensed.
