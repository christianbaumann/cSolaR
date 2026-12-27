# Delivery workflow

## Branches and pull requests

Code reaches `main` through a pull request. Documents go to `main` directly.

### Branches of a task folder

Each task folder `.agents/changes/<change>/` gets one feature branch and one pull request.

| Branch  | Name                 | Made from  | Worktree                          |
|---------|----------------------|------------|-----------------------------------|
| Feature | `<change>`           | `main`     | `.agents/worktrees/<change>`      |
| Task    | `task/<change>-<id>` | `<change>` | `.agents/worktrees/<change>-<id>` |

- The main checkout stays on `main`, because sessions share it.
- Reuse a feature branch that exists.
- Merge `main` into the feature branch before each new task worktree and before the PR. Do not
  rebase the feature branch.
- A new worktree needs `composer install`, `npm ci` and `uv sync --locked`.
- One task is one commit, with its tests and documents. A task branch may be amended or rebased
  until its merge; push it then with `--force-with-lease`.

### Gates

All tests run on this Mac, UI tests included. There are no selective or benchmark runs; a file state
that passed every check is not checked again, unless a later forced or CI run of it did not succeed
(`README.md` "Development setup").

- The gate of a push is `.githooks/pre-push`, which runs on the checked-out tree. Push a branch
  from the worktree that has it checked out.
- The gate of a PR is the full CI run, `tools/ci-local.sh`: the `ci` job under `act`, on the
  committed `HEAD` of the worktree it is run from. GitHub's automatic run is not a gate.
- Push without `lockf`: `pre-push` takes `gate.lock` of its worktree itself, only when it runs
  checks. A second run in that checkout waits; a skipped push does not. Do not call the hook or a
  push under that lock, or it waits for itself.
- Run each direct database or browser test under the same lock:

  ```bash
  lockf -k "$(git rev-parse --path-format=absolute --git-dir)/gate.lock" <command>
  ```

  Runs in different checkouts do not wait for each other.
- `tools/ci-local.sh` takes `tests.lock` of the git common directory, so that only one `act` job runs
  at a time; do not call it under `lockf`.
- A branch made before the per-checkout databases and lock still uses `csolar_test` and port 8765.
  Run its pushes and its database and browser tests under the old lock:

  ```bash
  lockf -k "$(git rev-parse --path-format=absolute --git-common-dir)/tests.lock" <command>
  ```

  `docker compose up` from such a branch recreates the database container without the grant for
  `csolar_test_%`; run `docker compose up -d --wait` from a current checkout afterwards.
- `docker compose up -d --wait` first. Do not run `docker compose down` while other worktrees exist.
- Never push or commit with `--no-verify`.

### Merge a task

1. Rebase the task branch onto the feature branch.
2. Run `/verify`.
3. Push the task branch. A green `pre-push` is the gate.
4. After a red gate, fix the task branch and start again at step 1.
5. In the feature worktree, run `git merge --ff-only task/<change>-<id>` and push. If the feature
   branch moved, start again at step 1.
6. Update the task files.
7. Remove the task worktree, and the task branch here and on `origin`.

### Task and design files

- They stay on `main`. Edit them in the main checkout; feature and task branches never do.
- After each task merge, commit them and push `main`. This is the one permitted progress commit.
- The status `done` means merged into the feature branch.

### Bring the feature branch to `main`

When all tasks of the folder are done. A blocked task stops the PR.

1. Merge `main` into the feature branch and push it.
2. Run `tools/ci-local.sh` in the feature worktree.
3. Fix a red run in a new task worktree, per "Merge a task", and run the script again.
4. Open the PR with `gh pr create`.
5. When the script is green and `main` has not moved, run `gh pr merge --merge`. If `main` moved,
   start again at step 1; after any other fix, at step 2.
6. Merge `origin/main` into the main checkout. Remove the feature worktree and branch.

### Changes without a task folder

Work on a branch in a worktree made from `main`, push it, then run the script and open and merge the
PR as above.
