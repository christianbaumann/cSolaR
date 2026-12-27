#!/bin/bash
# Runs the CI job of .github/workflows/ci.yml with act, on a plain clone of the committed HEAD.
# Always runs; only a green run leaves the state recorded, so that pre-push skips it.
# Needs act, Docker and Node, and builds the runner image of tools/ci-image first.
# Takes the test lock itself, so do not call it under lockf.
# The job gets ports of its own, so the local database and its test runs go on.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
image=csolar-act

if [ "${1-}" != --locked ]; then
  common=$(git -C "$root" rev-parse --path-format=absolute --git-common-dir)
  exec lockf -k "$common/tests.lock" "$root/tools/ci-local.sh" --locked
fi

clone=$(mktemp -d)
trap 'rm -rf "$clone"' EXIT

. "$root/.githooks/green.sh"
commit=$(git -C "$root" rev-parse HEAD)
key=$(cd "$root" && green_key "$commit")
(cd "$root" && green_drop "$key")

# act cannot read the .git file of a worktree.
git clone --quiet --no-checkout "$root" "$clone/cSolaR"
git -C "$clone/cSolaR" checkout --quiet --detach "$commit"

cd "$clone/cSolaR"

# Unchanged versions come from Docker's build cache.
playwright=$(node -p 'require("./package-lock.json").packages["node_modules/playwright"].version')
ccsh=$(sed -n 's/.*codecharta-analysis@\([0-9.]*\).*/\1/p' .github/workflows/ci.yml)
docker build --tag "$image" --build-arg "PLAYWRIGHT_VERSION=$playwright" \
  --build-arg "CCSH_VERSION=$ccsh" tools/ci-image

act push --job check --rm --platform "ubuntu-latest=$image" --pull=false \
  --var CSOLAR_DB_PORT=33061 --var CSOLAR_WEB_PORT=8766

cd "$root"
green_store "$key"
