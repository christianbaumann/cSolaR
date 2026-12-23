---
id: 07
status: done
dependencies:
- 06
---

# Task 07: UI design and app shell

Dashboard and reports exist as empty, designed pages that later tasks fill independently.

## Outcome

A logged-in user sees a German interface that works on phone and desktop and can be installed on the home screen.

Commit subject: `✨ (ui): Add responsive German app shell, installable on phones`

## References

* `design.md#look-and-language`
* `design.md#mobile`
* `ui-design.md`
* Touches: `web/public/index.php`, `web/public/reports.php`, `web/public/layout/`, `web/src/View/widgets/` (empty partials `flow`, `stats`, `power`, `energy`), `web/public/assets/`, `web/public/manifest.webmanifest`, `web/public/sw.js`, `features/shell.feature`

## Work

* [x] Brainstorm the design with the user (mockups); record the result in this change folder before coding
* [x] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [x] Build layout, navigation, colour and type tokens, one slot per widget, vendored ECharts
* [x] Add PWA manifest and a service worker without data cache
* [x] Every new page requires login; keep logout as a button; manifest and icons load without login; style the login page

## Verification

* [x] The user approved the design
* [x] No horizontal scroll at 360 px; usable at desktop width
* [x] The manifest passes an automated installability check, if stable; the check on real phones happens at deployment
* [x] Both pages require login
* [x] All hooks and checks pass
