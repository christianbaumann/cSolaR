# shellcheck shell=bash
# Checks shared by pre-commit, pre-push and CI. Sourced, not run.
# Each function runs one tool chain within a time limit.

cd "$(git rev-parse --show-toplevel)" || exit 1
# Git exports these to hooks; tests that call git must not inherit them.
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE

limited() {
  local seconds=$1
  shift
  perl -e 'alarm shift; exec @ARGV or die "$ARGV[0]: $!\n"' "$seconds" "$@"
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
