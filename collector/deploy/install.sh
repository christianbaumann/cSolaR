#!/bin/bash
# Installs or updates the collector as a systemd service. Run again after a new version.
# DESTDIR=<dir> only writes the files below <dir> and leaves systemd alone.
set -eu
umask 022

root=${DESTDIR:-}
python=${PYTHON:-/usr/bin/python3}
source=$(cd "$(dirname "$0")/.." && pwd)
target=$root/opt/csolar/collector
settings=$root/etc/csolar/config.toml
unit=csolar-collector.service

if [ -z "$root" ] && [ "$(id -u)" -ne 0 ]; then
  echo "run it with sudo" >&2
  exit 1
fi
if ! "$python" -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
  echo "needs Python 3.11 or newer as $python" >&2
  exit 1
fi

rm -rf "$target"
for package in . adapters domain; do
  install -d -m 755 "$target/$package"
  install -m 644 "$source/$package"/*.py "$target/$package/"
done

install -d -m 755 "$root/etc/csolar" "$root/etc/systemd/system"
[ -e "$settings" ] || install -m 600 "$source/config.example.toml" "$settings"
chmod 600 "$settings"
sed "s|/usr/bin/python3|$python|" "$source/deploy/$unit" >"$root/etc/systemd/system/$unit"

[ -z "$root" ] || exit 0

systemctl daemon-reload
# Without it, time-sync.target does not wait for the clock.
systemctl enable systemd-time-wait-sync.service ||
  echo "check that this host waits for time synchronisation" >&2
systemctl enable "$unit"
if cmp -s "$settings" "$source/config.example.toml"; then
  echo "fill in $settings, then: sudo systemctl start csolar-collector"
else
  systemctl restart "$unit"
fi
