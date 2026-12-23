---
datetime: 2026-12-22T18:16:23+01:00
author: Christian Baumann
tags: [solar, portal, rct, evcc, home-assistant, php]
---

# cSolaR: own replacement for the RCT Power Portal

## Context

- RCT Power is insolvent, `rct-portal.com` offline since early December 2026 ([pv magazine](https://www.pv-magazine.de/2026/09/16/speicheranbieter-rct-power-meldet-insolvenz-an/), [forum](https://www.photovoltaikforum.com/thread/266616-rct-portal-nun-offline/))
- Goal: an open-source replacement with the portal's functions plus the car, on own webspace (PHP, MySQL)
- Site-specific facts: `local/`, git-ignored
- At home: Home Assistant (HA) and evcc, each on a Raspberry Pi
- Constraint: website has no access to the home network; software on a Pi pushes data

## Architecture

![Architecture](diagrams/architecture.drawio.png)

## Scope

Reference for behaviour: [portal end user manual](https://www.rct-power.com/en/power-storage/downloads?file=files%2FDownload-Bereich%2FDownload+Bereich+EN%2F8.2+RCT+Power+Portal%2FManual_RCT-Power-Portal_23V3EN_End-user.pdf), chapter 6.

| Area | First release | Later |
|---|---|---|
| Dashboard | energy flow incl. car, status, autarky and self-consumption per period, today/total kWh, CO2 | weather, installation photo |
| Reports | 5-min power chart, energy bars (day to total), export | charging sessions with solar share and cost |
| Other pages | login | installation (inverter, battery), alarms |

## Key Decisions

### Data sources

- **Decision:** Collector reads the HA API (inverter, via the [RCT Power integration](https://github.com/weltenwort/home-assistant-rct-power-integration)) and the evcc [`/api/state`](https://docs.evcc.io/en/reference/state) (car).
- **Reason:** No new connection to the inverter (HA and evcc both read it today). HA already has power, energy counters, SoC, SoH, faults.
- **Trade-offs:** Data stops if HA stops; only values the integration exposes. Rejected: direct `rctclient` on port 8899 (parallel clients not documented), HA `rest_command` (weak buffering). evcc gives no compatibility promise for `/api/state`. Comparison: [options page](brainstorm/demo.html).

### Collector

- **Decision:** Python, systemd service on the evcc Pi.
- **Reason:** Independent of the HA installation type.
- **Trade-offs:** Needs network access and a token for the HA API. Rejected: HA add-on, Docker on the HA Pi, Java.

### Transfer to the website

- **Decision:** HTTPS POST with a token to a PHP endpoint; push every 30 s; local buffer while offline; 5-min values stored permanently.
- **Reason:** Database stays closed to the internet; outages lose no data.
- **Trade-offs:** Live values up to 30 s old, some up to 180 s (HA integration's slower polling group). Rejected: remote MySQL writes, 10 s, 5 min.

### Website stack

- **Decision:** Plain PHP, MySQL, JavaScript with [ECharts](https://echarts.apache.org/), no build step.
- **Reason:** Runs on the existing webspace, little to maintain.
- **Trade-offs:** No framework conveniences (Laravel, Slim rejected).

### Mobile

- **Decision:** Responsive layout, installable on the home screen (PWA), no offline data.
- **Reason:** Phone use is a requirement.
- **Trade-offs:** No values without a connection.

### Accounts

- **Decision:** Several household accounts, created by script; all see the same data; admin resets passwords.
- **Reason:** Small closed user group.
- **Trade-offs:** No registration, password mail, or roles.
- **Login:** lasts 90 days, renewed on use; sessions live in the database, not in files below the existing website's document root; a newly set password ends that user's logins
- **Failed logins:** after 10 from one connection within 15 minutes, further tries are refused (no delay, parallel guessing would get around it); this also blocks household members at home who are not logged in
- **Passwords:** at least 12 characters, no composition rules

### First release

- **Decision:** Dashboard and reports; car only in the energy flow.
- **Reason:** Smallest useful portal.
- **Trade-offs:** Installation, alarms, charging sessions, weather and photo come later.

### History

- **Decision:** Import CSV exports scraped from the former portal; fill the gap up to go-live from the inverter's internal log, HA statistics as fallback.
- **Reason:** Keeps the 5-min history.
- **Trade-offs:** Log retention unverified. HA statistics are hourly; hourly values are accepted for older parts of the gap (HA recorder settings stay unchanged). The log read is a one-time direct inverter access.

### Look and language

- **Decision:** German only, [UI design](ui-design.md). The energy flow follows the layout of the former portal.
- **Reason:** Familiar picture for the household; own icons, colours and name, no RCT branding.
- **Trade-offs:** More design effort; no English or Czech.

### Process

- **Decision:** Per slice: "three amigos" session (business, development, testing), then Gherkin scenarios, approved before code, executed as tests. Test first, lowest pyramid layer, one test per failure mode; production and test code never change in the same edit; bugs get the reproducing test first. One commit per slice with docs. Gitmoji subjects. `CLAUDE.md` (agents) under 100 lines, `README.md` for humans.
- **Reason:** Same guardrails as `cbView` and `conf-export-ext`.
- **Trade-offs:** More ceremony per slice.

### Quality gate

- **Decision:** `.githooks/`: `commit-msg` (gitmoji), `pre-commit` (lint, fast tests, `ccsh gate`; only the checks the staged files need), `pre-push` (all tests, local). GitHub Actions and Dependabot. Limits: 400 lines per file, 10 per function, complexity 10, 4 parameters; no cycles. Hexagonal core, typed errors. Playwright without retries, golden files, timeouts on anything that can hang, documented manual checks.
- **Reason:** Limits enforced by machine, not by memory.
- **Trade-offs:** No remote test machine, performance budgets or documentation tests. If `ccsh` metrics for PHP/Python fail, linter rules replace them.

### Hosting and upload

- **Decision:** Shared webspace with PHP 8.3 and MariaDB 10.11; upload by FTPS (explicit TLS); no server shell assumed.
- **Reason:** Runs on common low-cost hosting.
- **Trade-offs:** Plain FTP rejected: password in clear text. Account creation, schema changes and CSV import must run from outside (phpMyAdmin, HTTPS endpoint).

### License

- **Decision:** Open source under GPL-3.0-or-later.
- **Reason:** Changes to distributed copies must stay open.
- **Trade-offs:** MIT and Apache-2.0 rejected (allow closed derivatives).

## File layout

```text
contract/           ingest JSON schema, example payloads
collector/          Python: domain, adapters (HA, evcc, HTTP), buffer
tools/csv_import/   one-time history import, runs on the Mac
tools/gapfill/      one-time gap fill
web/public/         pages, one PHP file per API endpoint, one JS and CSS file per widget
web/src/            domain, storage, auth, page layout and widget partials (not reachable over HTTP)
web/sql/            numbered schema files, applied in phpMyAdmin
.githooks/ .github/
```

## Interfaces

- **One write path:** collector, CSV import and gap fill send to `api/ingest.php`, token in header `X-Api-Token`
- **Payload:** `live` (latest snapshot), `buckets` (5-min averages), `days` (daily kWh); all optional
- **Idempotent upsert:** same key overwrites only the fields that are present; sending twice changes nothing
- **Live data:** house and car values each keep their own timestamp; a source missing from a payload keeps its values and old timestamp, so readers can tell they are stale
- **Car charge level:** keeps its own timestamp; not sent while unplugged, the portal shows the last plugged-in value with its time; a collector setting switches it off, since not everybody has a source for it (evcc reads it from Tibber here)
- **Live order:** a snapshot older than the stored one is ignored; one more than 5 minutes in the future rejects the request
- **Requests:** stored completely or not at all; at most 1 MiB
- **5-min values:** the sender calculates them; the server only stores
- **Units:** watts and UTC in storage, Europe/Berlin on screen; `days` are local dates
- **Signs:** grid negative = feed-in, battery negative = charging
- **Daily kWh:** stored value, else calculated from 5-min values of the Berlin day, negative values counting as zero (grid: feed-in and draw separately); a day calculated from only part of its intervals is marked incomplete; no data means unknown
- **Self-consumption** = (PV - feed-in) / PV; **autarky** = (consumption - grid draw) / consumption
- **CO2:** 344 g per kWh, named constant (from [another replacement portal](https://github.com/stamboly/free-power-portal-for-rct), not from RCT)
- **Test tools:** Python: Ruff, pytest, pytest-bdd; PHP: PHPStan, PHPUnit; web: ESLint, `node --test`, Playwright with playwright-bdd; local server: `php -S` and MariaDB 10.11 in Docker

## History data: import rules

| Files | Content |
|---|---|
| `Leistung-*.csv` | 5-min power |
| `Energie-*.csv` with header `PV Erzeugung` | daily kWh |
| other `Energie-*.csv` | 5-min power of another date than the file name says |

- Take dates from the rows, never from file names; deduplicate
- Columns: PV total, AC total, consumption, grid (negative = feed-in), battery (negative = charging), SoC %, external power
- No PV string A/B values, so history has none
- Daily energy for other days must be derived from 5-min power
- Household data: do not commit the CSVs to this repo

## Open points

| Point | Needed for |
|---|---|
| PHP and MariaDB version shown by the host | confirm targets |
| HA installation type | HA token and API setup |
| Inverter log: how far back | gap fill |
| `ccsh` PHP and Python metrics | quality gate |

## Related

- Other replacements, not used (no PHP hosting or car seen): [local Docker portal](https://github.com/stamboly/free-power-portal-for-rct), [HA dashboard](https://github.com/michael-hatz/hatz-power-portal-for-rct)
