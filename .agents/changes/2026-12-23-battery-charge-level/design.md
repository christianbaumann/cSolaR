---
datetime: 2026-12-23T18:44:44+01:00
author: Christian Baumann
tags: [dashboard, flow-widget, battery]
---

# Battery icon shows the charge level

## Context

- Flow widget, battery node: the icon is a fixed three-bar `battery-medium`, whatever the charge.
- The `%` (`.flow-level`) sits inside the circle, above the icon.
- Goal: `%` below the icon; icon matches the charge.
- Out of scope: car node (no battery icon, its `%` stays), API, storage, collector.

Drafts: [prototype/battery-drafts.html](prototype/battery-drafts.html). Open in a browser; the
chosen variant is preselected (A, charging, inside, black/white). "Send" needs the removed draft
server and only prints the choices.

## Target

```text
    .-------.
   /         \
  |  [███  ]▌ |   fill width = battery_soc
   \   62 %  /    .flow-level below the icon
    '-------'
     0,60 kW
      Laden
```

| Situation | Fill | `%` | Animation |
|---|---|---|---|
| Charging (`data-flow="out"`) | charge level | shown | yes |
| Discharging, idle | charge level | shown | no |
| Value old (`levelStale`) | greyed | greyed | no |
| Charge unknown | none (empty outline) | none | no |
| Reduced motion | charge level | shown | no |

## Data flow

```diff
 api/live.php
   flow.js render
     flowModel            (flow-model.js)
+      battery node also returns the charge as a number
     showNode
+      set the fill width and grey state of the battery icon
     showLink             unchanged: its data-flow drives the animation through CSS
```

## Interface

Fixed so that the tasks can be built separately.

- Icon `assets/icons/battery.svg` (class `icon-battery`): outline, `rect.flow-fill`,
  `rect.flow-ghost` (hidden unless animated).
- `flowModel`: `nodes.battery.charge` is 0 to 100, or `null` if unknown.
- `flow.js` sets on the icon: `--charge-width` (0 to 168 `viewBox` units) and class `stale`.
- Charging: CSS only, `.flow-link[data-node='battery'][data-flow='out'] + .flow-node`.

## Files (under `web/`)

| File | Change |
|---|---|
| `public/assets/icons/battery-medium.svg` | outline plus fill rectangles; rename, e.g. `battery.svg` |
| `src/View/widgets/flow.php` | new icon name |
| `public/assets/widgets/flow-model.js` | numeric charge on the battery node |
| `public/assets/widgets/flow.js` | fill width, grey state |
| `public/assets/widgets/flow.css` | battery `.flow-level` position, grey state, animation |

Geometry from the prototype (icon `viewBox` 256 x 256):

- Fill: `x=32 y=88 height=80 rx=6`, width `168 * soc / 100`, at least 8 when `soc > 0`.
- `%`: about 45px below the top of the node (today 6px). Battery only; `.flow-level` is shared
  with the car.

## Key Decisions

### Icon with exact fill

- **Decision:** Horizontal battery whose fill width equals the charge.
- **Reason:** The icon matches the actual value.
- **Trade-offs:** Own SVG instead of the unchanged Phosphor icon. Rejected: four 25 % segments
  (90 % and 100 % look the same), five fixed icons (40 % and 62 % look the same), upright battery
  (breaks with the current horizontal icon).

### Animation while charging only

- **Decision:** A translucent layer grows from the level to full and fades, repeating (1.6s).
- **Reason:** Shows charging on the icon without hiding the real level.
- **Trade-offs:** Discharging has no icon animation; the flow dots show it. Rejected: animation in
  both directions, no animation.

### `%` inside the circle, below the icon

- **Decision:** Keep it in the circle.
- **Reason:** No extra height in the 380px flow picture.
- **Trade-offs:** Small text (0.7rem). Rejected: under the circle, above the kW value.

### Black / white fill

- **Decision:** Fill takes the text colour.
- **Reason:** `app.css` reserves colour for flow dots and ratio bars.
- **Trade-offs:** A low charge does not stand out. Rejected: green; green/amber/red by level.

### Unknown, old and reduced motion

- **Decision:** As in the table above.
- **Reason:** Matches the widget: unknown is never 0, old values are grey, motion respects
  `prefers-reduced-motion`. Proposed in the brainstorm, not objected to.
- **Trade-offs:** Empty outline without `%` is the only sign of an unknown charge.

## Open points

- Animating the width of an SVG `rect` from CSS: check in Safari (the prototype was only
  screenshotted in Chromium). Fallback: `transform: scaleX`.
- Gherkin scenarios need user approval before code (project `CLAUDE.md`).
