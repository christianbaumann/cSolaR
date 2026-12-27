# Handover, 2026-12-27

Phase: implement, `/implement-tasks .agents/changes/2026-12-26-faster-gates`. Paused by the user.

Confirmed by the user: design, split, scenarios for 01 to 03, the four design changes below.
Not confirmed: scenarios for 04 and 05 (not drafted yet); the second commit of task 01.

## Next steps

1. Task 01: push the task branch (full `pre-push`, under the test lock). Then ff-only merge into
   `2026-12-26-faster-gates`, push, update the task file and `design.md`, remove worktree and branch.
2. Task 03: rebase (overlaps 01 in `tools/ci-local.sh`, `README.md`), push, merge.
3. Task 02: rebase (overlaps in `ci-local.sh`, `ci.yml`, docs), rerun its two open checks, `/verify`,
   push, merge.
4. Draft scenarios for 04 (needs 02) and 05 (needs 01, 02); get approval.
5. Merge `main` into the feature branch before each new task worktree and before the PR.

## Paused tasks

Released. Resume these first. To take one, delete its row, commit, push.

| task | branch | worktree | done so far | next step | CI run |
|---|---|---|---|---|---|
| 01 | `task/2026-12-26-faster-gates-01` | `.agents/worktrees/2026-12-26-faster-gates-01` | `093814f` verified; `9556f90` fixes a Sankey test step; not pushed | push | none |
| 02 | `task/2026-12-26-faster-gates-02` | `.agents/worktrees/2026-12-26-faster-gates-02` | `f79396c`, `ci-local.sh` green; not verified, not pushed | rebase, open checks, `/verify` | none |
| 03 | `task/2026-12-26-faster-gates-03` | `.agents/worktrees/2026-12-26-faster-gates-03` | `5d7eb5a`, verified, `ci-local.sh` green twice; not pushed | rebase after 01, push | none |

Feature branch `2026-12-26-faster-gates` is at `91c04e5`, not on `origin`.

## Design changes to record in `design.md` after the merges

- 01: key taken before the run; record only if the tree is clean before and after and the key is
  unchanged. Scenario for a commit made during the run added.
- 02: database grant inline in `docker-compose.yml`, no `tests/db/grant.sql`. CI runs it in a PHP
  step with a known root password. Web port 20000 + hash mod 10000; `act` uses 33061 and 8766.
- 03: `--with-deps` dropped under `act` (14.0 s against 2.3 s). `ci-local.sh` needs Node on the host.

## Step times for the PR (task 03)

| Step | Before | After (two runs) |
|---|---|---|
| Install ccsh | 6.5 s | 0.25 s, 0.04 s |
| Install Chromium | 92.3 s | 1.1 s, 0.4 s |

## Open points and failed attempts

- Task 01's first push was red: `flow_sankey` "A small flow stays visible", band 0 px. Cause: a
  redraw detached the band between locating and measuring it. Fixed in `9556f90`. Only that
  scenario was run since.
- Task 02 not met yet: the three suites at once, and `pre-push` in two checkouts at once. The
  failing Ctrl-C test ran under `&`, which likely ignores SIGINT (unproven); rerun with `set -m`.
  Task 04 must allow for this.
- Until 02 is merged everywhere, `docker compose up` from an old checkout recreates the database
  container without the grant: new-style runs need their own `up` first.
- Task 01: the first full run hit the 300 s pytest limit at load above 200.
- The user's task message says UI tests run only on GitHub Actions; the delivery workflow says all
  local. Followed the workflow and told the user; no answer.
- The 5-minute status cron is deleted.
- Deletable: clone `/private/tmp/claude-501/s/141723426138/scratchpad/t02-second` (from task 02).
- No task is blocked.
