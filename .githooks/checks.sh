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
