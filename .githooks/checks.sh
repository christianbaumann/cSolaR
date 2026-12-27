# shellcheck shell=bash
# Checks shared by pre-commit, pre-push and CI. Sourced, not run.
# Each function runs one tool chain within a time limit.

cd "$(git rev-parse --show-toplevel)" || exit 1
# Git exports these to hooks; tests that call git must not inherit them.
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE

# Without the lock of lock_checkout: a process left behind by a check must not keep it.
limited() {
  local seconds=$1
  shift
  perl -e 'alarm shift; exec @ARGV or die "$ARGV[0]: $!\n"' "$seconds" "$@" 9>&-
}

# Waits for the runs of this checkout, then holds its lock until the script ends. perl, because
# Linux has no lockf; both lock with flock(2), so "lockf -k <git dir>/gate.lock" excludes it too.
lock_checkout() {
  local folder
  folder=$(git rev-parse --path-format=absolute --git-dir) || return 1
  exec 9>>"$folder/gate.lock" || return 1
  perl -MFcntl=:flock -e '
    open(my $lock, ">&=", 9) or die "gate.lock: $!\n";
    exit 0 if flock($lock, LOCK_EX | LOCK_NB);
    warn "pre-push: waiting for another run in this checkout\n";
    flock($lock, LOCK_EX) or die "gate.lock: $!\n"'
}

# The web host of the hosting tests. Built apart so that a first build does not eat their time limit.
check_hosting_image() {
  limited 600 docker build --quiet -t csolar-hosting tests/hosting >/dev/null
}

check_python() {
  limited 120 uv run --locked ruff check . &&
    limited 120 uv run --locked ruff format --check . &&
    limited 300 uv run --locked pytest "$@"
}

check_php() {
  limited 300 vendor/bin/phpstan analyse --no-progress &&
    limited 300 vendor/bin/phpunit "$@"
}

check_js() {
  limited 120 npx --no-install eslint . &&
    limited 120 node --test "tests/js/**/*.test.js"
}

check_limits() {
  if ! command -v ccsh >/dev/null 2>&1; then
    echo "ccsh is missing: npm install --global codecharta-analysis@2.5.0" >&2
    return 1
  fi
  limited 300 ccsh gate --quiet
}

check_e2e() {
  limited 120 npx --no-install bddgen &&
    limited 900 npx --no-install playwright test --pass-with-no-tests
}

# Seconds the groups of an interrupted run have to clean up before they are killed.
grace=20
group_names=() group_pids=()

# Starts a check in a process group of its own, its output kept apart.
start_group() {
  local name=$1
  shift
  # Job control only here: without it a background job would ignore Ctrl-C.
  set -m
  # Without the lock of lock_checkout, like the commands of limited.
  (
    trap 'exit 130' INT
    "$@"
  ) >"$group_logs/$name" 2>&1 </dev/null 9>&- &
  set +m
  group_names+=("$name")
  group_pids+=("$!")
}

groups_alive() {
  local pid
  for pid in "${group_pids[@]}"; do
    if kill -0 -- "-$pid" 2>/dev/null; then return 0; fi
  done
  return 1
}

signal_groups() {
  local pid
  for pid in "${group_pids[@]}"; do kill "-$1" -- "-$pid" 2>/dev/null; done
}

# Hands the interrupt on, as Ctrl-C does not reach other process groups, and ends the run.
stop_groups() {
  local end=$((SECONDS + grace))
  trap '' INT TERM HUP
  signal_groups INT
  while groups_alive && [ "$SECONDS" -lt "$end" ]; do sleep 0.1; done
  signal_groups KILL
  rm -rf "$group_logs"
  exit 130
}

# Prints each output as a whole, in the order of the starts. Fails when any group failed.
finish_groups() {
  local i failed=
  for i in "${!group_pids[@]}"; do
    wait "${group_pids[i]}" || failed+=" ${group_names[i]}"
    echo "=== ${group_names[i]} ==="
    cat "$group_logs/${group_names[i]}"
  done
  [ -z "$failed" ] || echo "pre-push: failed:$failed" >&2
  [ -z "$failed" ]
}

start_all_groups() {
  start_group python check_python
  start_group php check_php --testsuite unit,db
  start_group js check_js
  start_group e2e check_e2e
}

# The slow check groups, side by side.
check_groups() {
  local status=0
  group_logs=$(mktemp -d) || return 1
  trap stop_groups INT TERM HUP
  start_all_groups
  finish_groups || status=1
  trap - INT TERM HUP
  rm -rf "$group_logs"
  return "$status"
}
