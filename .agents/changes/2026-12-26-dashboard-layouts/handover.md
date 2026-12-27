# Handover: dashboard layouts

Phase: implement. Tasks 01-06 are done and in `main` (PR #2). Left: follow-up fixes the user chose
after the merge, on branch `layout-polish` (from `main`, local only, not pushed).

Not confirmed by the user: the wording of the new and changed scenarios on `layout-polish`
(`features/flow_direct.feature`, `features/flow.feature`). Their intent is approved.

## Next steps

Fix 2 is done (`4323de5`) and `/verify` passed (fix `6d671a9`, ring line through the car's date).
Waiting for the user:

1. Approve the scenarios on `layout-polish` (`git diff main...layout-polish -- features`).
2. Decide on the proposed scenario "The ring line stays off the date of an old charge level".
3. Then merge `main` in, push, `tools/ci-local.sh`, PR, merge per `delivery-workflow.md`
   ("Changes without a task folder"), remove branch and worktree. `pre-push` has not run.

## Paused tasks

| task | branch | worktree | done so far | next step | CI run |
|---|---|---|---|---|---|
| polish | `layout-polish` | `.agents/worktrees/layout-polish` | fix 2, `/verify` | scenario approval | none |

## User answers (2026-12-27)

Questions from the end of the run:

1. Changed scenarios of tasks 05 and 06: keep all.
2. Direct paths behind numbers: reroute, with a test (done).
3. Sankey widths: relative (in `design.md`).
4. Texts touching at 360px and wider: fix and test 320px, 360px, desktop for all five layouts.
5. Test gaps: close both (done).
6. `CredentialsTest`: test equal password work, not time (done).
7. Deploy: the user does it, including `web/sql/03_preferences.sql`.

## Uncommitted and failed attempts

- Nothing uncommitted.
- `flow_sankey` "A small flow stays visible" can fail until the fix `9556f90` of faster-gates is in
  the branch.
- A sleeping Mac or high load makes time limits fail; `caffeinate -i` around a push helps with sleep.

## Other sessions

A `faster-gates` change runs on this checkout (own branches and worktrees). Left alone; it may change
the gates or `delivery-workflow.md`.
