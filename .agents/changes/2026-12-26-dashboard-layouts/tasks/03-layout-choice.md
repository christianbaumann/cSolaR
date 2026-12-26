---
status: done
id: 03
dependencies: []
---

# Task 03: Choose the flow layout per device

## Outcome

Each user chooses on "Einstellungen" which flow layout the phone and the computer show: "Ring" or
"Stern". "Stern" is the default.

Commit subject, e.g. `✨ (flow): Choose the layout per device`

## References

* `../design.md#target`, `../design.md#all-layouts-chosen-per-user-and-device`,
  `../design.md#layouts-as-self-contained-files`, `../design.md#rollout`
* Files:
  * new: `web/sql/03_preferences.sql`, `web/public/settings.php`, preference domain and storage in
    `web/src/`, `web/src/View/flow/{ring,star}.php`, `web/public/assets/flow/{ring,star}.{js,css}`
  * `web/src/View/{Page,Layout}.php`, `web/src/View/widgets/flow.php`,
    `web/src/Http/Portal.php` (the page needs the account name)
  * `web/public/assets/widgets/flow.{js,css}`: keep shared parts, move the ring geometry out; leave
    the `--car` definition to task 01
  * new nav icon in `web/public/assets/icons/`
  * `tests/python/test_pages.py`, `tests/python/website.py` (`ACCOUNT_TABLES`),
    `tests/e2e/steps/{shared,flow}.js`
* Features: new `features/settings.feature`, `features/flow.feature` (dot directions change with the
  default), `features/shell.feature` (third page), `features/battery.feature` (must stay green)

## Work

* [x] Get the Gherkin scenarios approved, then test first
* [x] Store per user the phone and desktop layout; no row or unknown id means `star`
* [x] Discover layouts from `View/flow/*.php`; each gives id (file name), German name, position,
  markup; its module exports `render(root, model)`
* [x] `flow.js` renders the model into every layout on the page; CSS at 45rem shows the right one
* [x] "Einstellungen": third navigation entry, two selections, save with form token, login required
* [x] Update `README.md` (setup: apply the new SQL file before deploying) and `CLAUDE.md` (layout
  folders, second write path)

## Verification

* [x] A new account sees "Stern" on phone and computer
* [x] A choice survives logout and applies on another browser; phone and computer differ if chosen so
* [x] Another user's choice stays unchanged
* [x] A post without a valid token or an unknown layout id changes nothing
* [x] "Ring" looks and behaves as before
* [x] In both layouts the dots run in the direction of the energy; no sideways scrolling at 320px
* [x] `.githooks/pre-push` passes

## Notes

Verified by /verify: pre-push green, scenarios, write-path checks, Ring pixel-compared with before, a third layout added with new files only. Deviations: below 414px the navigation puts icons above labels; additional files (flow-nodes.js, FlowLayout, FlowLayouts, FlowMarkup, SettingsForm, SettingsPage, Member). Before deploying, apply web/sql/03_preferences.sql on the host. The deploy uploads src/ before public/, so pages can return 500 briefly.
