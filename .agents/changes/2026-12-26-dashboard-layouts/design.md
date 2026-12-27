---
datetime: 2026-12-26T14:26:02+01:00
author: Christian Baumann
tags: [dashboard, flow-widget, charts, settings]
---

# Dashboard: chart colours, consumption tile, selectable flow layouts

## Context

- Reference for colours: [hatz-power-portal-for-rct](https://github.com/christianbaumann/hatz-power-portal-for-rct),
  `dist/hatz-power-portal-for-rct.js` (`RctTagesverlaufCard`, `RctMonatCard`).
- Flow diagram today: the ring carries no power but looks like a path, no reading direction, the car
  looks like a source, numbers sit on the lines.
- Drafts: [prototype/dashboard-drafts.html](prototype/dashboard-drafts.html), open in a browser
  (sample values). Its old colours are the current ones.

## Target

```text
settings.php  (Telefon [v]  Computer [v])
      |  POST, form token
      v
preferences (user, flow_phone, flow_desktop)          web/sql/03_preferences.sql
      |
      v
Overview: renders the chosen layout(s); CSS at 45rem shows phone or desktop
      +-- web/src/View/flow/<id>.php          \  one set per layout,
      +-- web/public/assets/flow/<id>.{js,css} / found by folder scan
flow.js + flow-model.js: poll, header status, values (shared by all layouts)
```

| id | Name | Draft | Shape |
|---|---|---|---|
| `ring` | Ring | 0 | today's picture |
| `star` | Stern (default) | A | solar top, grid left, house centre, battery right, car bottom, no ring |
| `direct` | Direkte Wege | B | arcs from source to consumer |
| `sankey` | Sankey | C | band width = kW |
| `bus` | Sammelschiene | D | solar and grid above a bus line; house, battery, car below |

## Colours

| Token | Series | Light | Dark |
|---|---|---|---|
| `--pv` | Erzeugung (line, dots) | `#d0191e` | same |
| `--house` | Hausverbrauch | `#555555` | lighter grey |
| `--grid` | Netz | `#33b2c5` | same |
| `--battery` | Batterie | `#17a01a` | same |
| `--soc` | Ladestand | `#5a2390` | lighter purple |
| `--car` | Auto | `#e07b00` | same |
| bars | Erzeugung / Eigenverbrauch / Einspeisung / Verbrauch / Netzbezug | `#e06666` / `#f1d96a` / `#22a422` / `#9a9a9a` / `#7cd3e2` | same |

## Key Decisions

### Chart style

- **Decision:** Reference colours and filled areas; charge level stays a line.
- **Reason:** Matches the reference; feed-in and charging show as areas below zero.
- **Trade-offs:** Areas overlap. Lines only rejected.

### One colour definition

- **Decision:** All series colours are tokens in `app.css`, used by charts, flow dots and the ratio
  bars of the statistics.
- **Reason:** One device, one colour.
- **Trade-offs:** Flow dots and ratio bars change too.

### Car colour

- **Decision:** Orange.
- **Reason:** Today's teal is almost the new grid cyan.
- **Trade-offs:** None relevant.

### Consumption tile

- **Decision:** "Verbraucht": total consumption of the selected period (Heute / Monat / Gesamt), car
  included, full width below the four tiles.
- **Reason:** Behaves like the other tiles; "Gesamt" gives the lifetime value.
- **Trade-offs:** Always-lifetime value rejected.

### All layouts, chosen per user and device

- **Decision:** All five layouts; one choice for phone, one for desktop, stored in the account.
  Phone = narrower than 45rem (the app's breakpoint).
- **Reason:** User's choice; follows the account to every device.
- **Trade-offs:** Five layouts to maintain; new table and write path. A narrow desktop window counts
  as phone. Browser storage rejected.

### Settings page

- **Decision:** Third navigation entry "Einstellungen", plain HTML form.
- **Reason:** User's choice.
- **Trade-offs:** A list below the diagram or previews on it rejected.

### Layouts as self-contained files

- **Decision:** A layout is a set of new files found by folder scan; no central list.
- **Reason:** Layouts can be built in parallel without touching the same files.
- **Trade-offs:** Order and name live in each layout's own file.

### Power split estimate

- **Decision:** Solar supplies house and car, then battery, then grid; battery and grid cover the
  rest. Used by Direkte Wege and Sankey.
- **Reason:** Only totals are measured; this order matches how the inverter prioritises.
- **Trade-offs:** Paths are estimates. Proportional split rejected (unlikely paths).

## Clarifications

- "Eigenverbrauch" ratio bar: `#f1d96a`; "Autarkie": `--battery`.
- Dark-theme `--house` and `--soc`: at least 3:1 against the card, checked by a test.
- Power split: the house is served before the car.
- Battery or grid unknown: no paths and no bands.
- Sankey: a node without flow stays, with "0,00 kW" and charge level, without a band.
- Sankey: "band width = kW" is relative to the current total, not a fixed kW scale, so small flows
  stay readable (`prototype/sankey-scale.html`).

## Rollout

`web/sql/03_preferences.sql` must be applied on the host in phpMyAdmin before the deploy that ships
the settings page; `tools/deploy.sh` does not upload SQL.
