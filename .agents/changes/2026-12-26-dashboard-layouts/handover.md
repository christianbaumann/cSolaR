# Handover: dashboard layouts

Phase: implement. Tasks 01-06 are done and in `main` (PR #2). Left: follow-up fixes the user chose
after the merge, on branch `layout-polish` (from `main`, local only, not pushed).

Not confirmed by the user: the wording of the new and changed scenarios on `layout-polish`
(`features/flow_direct.feature`, `features/flow.feature`). Their intent is approved.

## Next steps

1. Finish fix 2: move `.flow-word { margin-top: 2px }` from `assets/flow/bus.css` to
   `assets/widgets/flow.css`, add `margin-bottom: 2px` to the solar and grid `.flow-word` rule in
   `assets/flow/direct.css`. Run the flow features, commit with the uncommitted scenario. Untested.
2. `/verify` by a separate subagent; pre-push has not run on this branch.
3. Show the user the scenarios verbatim and wait for approval.
4. Merge `main` in, push, `tools/ci-local.sh`, PR, merge per `delivery-workflow.md`
   ("Changes without a task folder"), remove branch and worktree.

## Paused tasks

Released. Resume these first. To take one, delete its row, commit, push.

| task | branch | worktree | done so far | next step | CI run |
|---|---|---|---|---|---|
| polish | `layout-polish` | `.agents/worktrees/layout-polish` | `38f3347` direct paths clear of numbers; `69e53f5` test gaps; `8d01fe1` CredentialsTest | step 1 above | none |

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

- `layout-polish` worktree: `features/flow.feature` holds the fix 2 scenario, red by design (6 rows:
  Stern, Ring, Direkte Wege at 360 and 1280).
- Scratchpad script `run2.sh` of the fix agent starts with an already committed step: do not rerun.
- Full test runs can wait 25 min for the lock. A sleeping Mac or high load makes time limits fail;
  `caffeinate -i` around a push helps with sleep.

## Other sessions

A `faster-gates` change runs on this checkout (own branches and worktrees). Left alone; it may change
the gates or `delivery-workflow.md`.
