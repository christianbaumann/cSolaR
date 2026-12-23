"""The install script, run into a temporary root instead of the Pi's."""

import os
import stat
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).parents[2] / "collector/deploy/install.sh"


def install(root):
    env = {**os.environ, "DESTDIR": str(root), "PYTHON": sys.executable}
    subprocess.run(["bash", str(SCRIPT)], env=env, check=True, capture_output=True, timeout=20)


def test_install_is_repeatable_and_keeps_the_settings(tmp_path):
    install(tmp_path)
    settings = tmp_path / "etc/csolar/config.toml"
    assert stat.S_IMODE(settings.stat().st_mode) == 0o600
    settings.write_text("filled in")
    settings.chmod(0o644)
    install(tmp_path)

    assert settings.read_text() == "filled in"
    assert stat.S_IMODE(settings.stat().st_mode) == 0o600


def test_the_installed_program_starts(tmp_path):
    install(tmp_path)
    command = [sys.executable, "-m", "collector.main", str(tmp_path / "none.toml")]
    result = subprocess.run(
        command, cwd=tmp_path / "opt/csolar", capture_output=True, text=True, timeout=20
    )

    assert (result.returncode, "none.toml" in result.stderr) == (1, True)
    assert not (tmp_path / "opt/csolar/collector/config.toml").exists()


def test_the_unit_restarts_keeps_state_and_waits_for_the_clock(tmp_path):
    install(tmp_path)
    unit = (tmp_path / "etc/systemd/system/csolar-collector.service").read_text()

    for line in ("Restart=always", "StateDirectory=csolar", "After=network-online.target "):
        assert line in unit
    assert "time-sync.target" in unit
    assert f"ExecStart={sys.executable} -m collector.main" in unit
