# Handover: dashboard layouts

Phase: finished. Tasks 01-06 are in `main` (PR #2), the follow-up fixes too (PR #3).

Left for the user: the deploy, including `web/sql/03_preferences.sql`.

## Paused tasks

None.

## User answers (2026-12-27)

Questions from the end of the run:

1. Changed scenarios of tasks 05 and 06: keep all.
2. Direct paths behind numbers: reroute, with a test (done).
3. Sankey widths: relative (in `design.md`).
4. Texts touching at 360px and wider: fix and test 320px, 360px, desktop for all five layouts.
5. Test gaps: close both (done).
6. `CredentialsTest`: test equal password work, not time (done).
7. Deploy: the user does it, including `web/sql/03_preferences.sql`.

8. Later round: approve the scenarios, add the ring line one; UI tests stay on this Mac;
   implementers run `claude-sonnet-5-6`.

## Open points

- "The battery icon fills while it charges" (Sankey) failed once, error not kept, cause unknown.
  Keep the Playwright output if it fails again.
- The ring line scenario has about 0.2 px margin; other fonts could turn it red.
