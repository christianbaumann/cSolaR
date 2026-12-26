#!/bin/bash
# Runs the CI job of .github/workflows/ci.yml with act, on a plain clone of the committed HEAD.
# Needs act and Docker. Takes the test lock itself, so do not call it under lockf.
# The job brings its own database on the port of the local one, which is stopped meanwhile.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)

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

# act cannot read the .git file of a worktree.
git clone --quiet --no-checkout "$root" "$clone/cSolaR"
git -C "$clone/cSolaR" checkout --quiet --detach "$(git -C "$root" rev-parse HEAD)"

database=$(compose ps --status running --quiet mariadb)
[ -z "$database" ] || compose stop

cd "$clone/cSolaR"
act push --job check --rm --platform ubuntu-latest=catthehacker/ubuntu:act-latest
