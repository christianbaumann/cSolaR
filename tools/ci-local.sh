#!/bin/bash
# Runs the CI job of .github/workflows/ci.yml with act, on a plain clone of the committed HEAD.
# Always runs; a green run is recorded, so pre-push skips that state.
# Needs act, Docker and Node, and builds the runner image of tools/ci-image first.
# Takes the test lock itself, so do not call it under lockf.
# The job brings its own database on the port of the local one, which is stopped meanwhile.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
image=csolar-act

if [ "${1-}" != --locked ]; then
  common=$(git -C "$root" rev-parse --path-format=absolute --git-common-dir)
  exec lockf -k "$common/tests.lock" "$root/tools/ci-local.sh" --locked
fi

compose() {
  docker compose -f "$root/docker-compose.yml" "$@"
}

clone=$(mktemp -d)
database=
restore() {
  rm -rf "$clone"
  [ -z "$database" ] || compose start --wait
}
trap restore EXIT

. "$root/.githooks/green.sh"
commit=$(git -C "$root" rev-parse HEAD)

# act cannot read the .git file of a worktree.
git clone --quiet --no-checkout "$root" "$clone/cSolaR"
git -C "$clone/cSolaR" checkout --quiet --detach "$commit"

database=$(compose ps --status running --quiet mariadb)
[ -z "$database" ] || compose stop

cd "$clone/cSolaR"

# Unchanged versions come from Docker's build cache.
playwright=$(node -p 'require("./package-lock.json").packages["node_modules/playwright"].version')
ccsh=$(sed -n 's/.*codecharta-analysis@\([0-9.]*\).*/\1/p' .github/workflows/ci.yml)
docker build --tag "$image" --build-arg "PLAYWRIGHT_VERSION=$playwright" \
  --build-arg "CCSH_VERSION=$ccsh" tools/ci-image

act push --job check --rm --platform "ubuntu-latest=$image" --pull=false

cd "$root"
key=$(green_key "$commit")
green_store "$key"
