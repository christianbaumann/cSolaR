---
datetime: 2026-12-27T22:50:09+0100
author: Christian Baumann
tags: [docs, readme, screenshots]
---

# README slimming

Goal: [`README.md`](../../../README.md) as short front page with screenshots; detail in `docs/`.

## Today

505 lines, no screenshots:

| Kind | Lines (approx.) |
|---|---|
| Operate: server, publish, accounts, phone, collector | 200 |
| Behaviour: overview, colours, reports, settings | 90 |
| Migrate: history import, gap fill | 80 |
| Develop: setup, contract, limits, vendored | 75 |
| Rest: intro, install order, real-data check, license | 60 |

## Target

```
README.md            ~80 lines
├── # cSolaR         what, for whom (2 lines)
├── screenshots
├── How it works     ASCII: Home Assistant + evcc -> collector -> website -> MariaDB
│                    CSV history, gap fill -> website
├── Features         ~5 bullets
├── Installation     ordered steps, links into docs/
├── Development      3 lines + link
└── License

docs/
├── setup.md         server setup, publish, accounts, phone
├── collector.md     install, run by hand, what is sent, refused rows
├── migration.md     history import, gap fill, check with real data
├── development.md   dev setup, hooks, ingest contract, limits, vendored files
├── behaviour.md     only if needed, see below
└── img/*.png        screenshots
```

## Key Decisions

### Split into docs/

- **Decision:** Front page in `README.md`, detail in topic files under `docs/`.
- **Reason:** Readers see purpose and look first; each task has one place.
- **Trade-offs:** More files and cross-links. Rejected: one trimmed file (~250 lines, still long);
  `<details>` folds (same bulk).

### Cut behaviour descriptions

- **Decision:** Delete overview, colours, report and settings prose. README keeps: UI is German;
  "Direkte Wege" and "Sankey" paths are estimates; sign convention (grid negative = feed-in,
  battery negative = charging).
- **Reason:** Visible in screenshots or on screen, specified in [`features/`](../../../features/).
- **Trade-offs:** No prose manual. Before deleting, check each fact against screen and
  `features/`; facts found in neither go to `docs/behaviour.md`.

### Tighten moved text

- **Decision:** Shorten wording while moving; facts and commands unchanged.
- **Reason:** Moving verbatim keeps the bloat.
- **Trade-offs:** Larger diff, needs a check that no fact or command got lost.

### Four screenshots, light theme

- **Decision:** Overview on computer (flow and statistics), power report, energy report, overview
  on phone.
- **Reason:** Covers what the portal does.
- **Trade-offs:** No dark theme, other flow layouts, settings or login.

### Invented data

- **Decision:** An invented sunny day, sent through `api/ingest.php` to a local test instance
  ([`tests/e2e/serve.py`](../../../tests/e2e/serve.py)).
- **Reason:** Household data must not be committed.
- **Trade-offs:** Not a real system's curves. Uses the shared test database, so run under the test
  lock ([delivery workflow](../../../.claude/rules/delivery-workflow.md)).

### One-off capture script

- **Decision:** Capture script is not committed.
- **Reason:** Screenshots change rarely; no extra code to maintain.
- **Trade-offs:** Retaking them after UI changes means writing it again.

### Screenshots in docs/img/

- **Decision:** PNG files in the repository under `docs/img/`.
- **Reason:** Versioned with the text; outside `web/`, so never deployed.
- **Trade-offs:** Repository grows. Rejected: GitHub attachments (not in repo).

### Update pointers

- **Decision:** Adjust the README pointer in [`CLAUDE.md`](../../../CLAUDE.md) and all internal
  anchors.
- **Reason:** `CLAUDE.md` names the README for setup, hooks, limits and server configuration.
- **Trade-offs:** None.

### Direct to main

- **Decision:** One commit per task on `main`, explicit paths, pushed; no branch or PR.
- **Reason:** Docs only; the delivery workflow sends documents to `main` directly.
- **Trade-offs:** No PR review. `pre-push` gate still applies.

### Only the front page task edits README.md

- **Decision:** Tasks 02-05 read `README.md` and write their `docs/` file; task 06 removes the text.
- **Reason:** Parallel tasks, no file written twice.
- **Trade-offs:** Text exists twice on `main` until 06 lands.

### Fixed link targets

- **Decision:** File names and headings below are fixed; 06 checks every link and anchor.
- **Reason:** 02-05 can link each other before the targets exist.
- **Trade-offs:** Links may dangle until all of 02-05 are on `main`.

Section titles move unchanged, as `##` headings; their `###` subsections keep their titles:

| File | `#` title | `##` headings |
|---|---|---|
| `docs/setup.md` | Setup | Server setup, Publish, Accounts, Install on a phone |
| `docs/collector.md` | Collector | Install as a service, Run by hand, What is sent, Refused rows (now `##`) |
| `docs/migration.md` | Migration | History import, Gap fill, Check with real data |
| `docs/development.md` | Development | Development setup, Ingest contract, Limits, Vendored files |

The Collector anchor becomes `collector.md` itself.

### Screenshot approval

- **Decision:** Task 01 shows the screenshots to the user before committing.
- **Reason:** Visual quality is a judgement of the user.
- **Trade-offs:** Task 01 waits for an answer.
