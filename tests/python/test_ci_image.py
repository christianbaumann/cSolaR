"""The local CI run, with stand-ins for docker and act that note how they were called."""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

ROOT = Path(__file__).parents[2]
CI = ".github/workflows/ci.yml"
ENV = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
NOTE = '#!/bin/sh\necho "$(basename "$0") $*" >> "$CALLS"\n'
FAKES = {
    "docker": NOTE + '[ "$1" != build ] || [ ! -e "$CALLS.broken" ]\n',
    "act": NOTE,
    "npm": NOTE,
}

scenarios("../../features/ci_image.feature")


def fake(folder, name, script):
    folder.mkdir(exist_ok=True)
    (folder / name).write_text(script)
    (folder / name).chmod(0o755)


class LocalCi:
    def __init__(self, root):
        self.repo, self.bin, self.log = root / "repo", root / "bin", root / "calls"
        for name, script in FAKES.items():
            fake(self.bin, name, script)
        for name in ("tools/ci-local.sh", ".githooks/green.sh", CI):
            (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, self.repo / name)
        self.git("init", "-q")

    def git(self, *args):
        identity = ("-c", "user.name=t", "-c", "user.email=t@example.org")
        command = ["git", *identity, "-c", "core.hooksPath=none", *args]
        subprocess.run(command, cwd=self.repo, env=ENV, check=True, capture_output=True, timeout=10)

    def lock(self, version):
        packages = {"node_modules/playwright": {"version": version}}
        (self.repo / "package-lock.json").write_text(json.dumps({"packages": packages}))

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "state", "--allow-empty")

    def run(self, command, path):
        env = {**ENV, "PATH": f"{self.bin}{os.pathsep}{path}", "CALLS": str(self.log)}
        return subprocess.run(
            command, cwd=self.repo, env=env, capture_output=True, text=True, timeout=20
        )

    def run_ci(self):
        return self.run(["tools/ci-local.sh", "--locked"], ENV["PATH"])

    def calls(self, start):
        lines = self.log.read_text().splitlines() if self.log.exists() else []
        return [line for line in lines if line.startswith(start)]

    def build_argument(self, name):
        return re.search(rf"{name}=(\S+)", self.calls("docker build")[-1]).group(1)


@pytest.fixture
def ci(tmp_path):
    local = LocalCi(tmp_path)
    local.lock("1.66.1")
    local.commit()
    return local


@given(parsers.parse("package-lock.json had named Playwright {version}"))
@given(parsers.parse("the last commit had named Playwright {version}"))
@given(parsers.parse("a commit had since changed package-lock.json to Playwright {version}"))
def committed_version(ci, version):
    ci.lock(version)
    ci.commit()


@given(
    parsers.parse("package-lock.json had been changed to Playwright {version} without committing")
)
def uncommitted_version(ci, version):
    ci.lock(version)


@given(parsers.parse("the CI job had been run locally with Playwright {version}"))
def earlier_run(ci, version):
    committed_version(ci, version)
    assert ci.run_ci().returncode == 0


@given(parsers.parse("ci.yml had named ccsh {version}"))
def ccsh_version(ci, version):
    assert f"codecharta-analysis@{version}" in (ci.repo / CI).read_text()


@given("the runner image had not existed in any registry")
def local_image():
    """A tag without a registry host; nothing to set up."""


@given("the runner image could not be built")
def broken_build(ci):
    Path(f"{ci.log}.broken").touch()


@given("a runner had ccsh installed")
def ccsh_installed(ci):
    fake(ci.bin, "ccsh", NOTE)


@given("a runner had not had ccsh installed")
def ccsh_missing(ci):
    assert not (ci.bin / "ccsh").exists()


@when("the CI job is run locally", target_fixture="result")
def run_locally(ci):
    return ci.run_ci()


@when("the CI job sets up ccsh", target_fixture="result")
def set_up_ccsh(ci):
    step = re.search(r"run: (.*codecharta-analysis@.*)", (ci.repo / CI).read_text()).group(1)
    return ci.run(["bash", "-e", "-c", step], "/usr/bin:/bin")


@then(parsers.parse("the runner image will be built for Playwright {version}"))
def built_for(ci, result, version):
    assert result.returncode == 0, result.stderr
    assert ci.build_argument("PLAYWRIGHT_VERSION") == version


@then("the image build will have the same inputs as before")
def same_inputs(ci, result):
    first, second = ci.calls("docker build")
    # The folder of the throwaway clone differs; its content is what counts.
    assert re.sub(r"\S+/cSolaR/", "", first) == re.sub(r"\S+/cSolaR/", "", second)


@then(parsers.parse("the runner image will be built with ccsh {version}"))
def built_with_ccsh(ci, result, version):
    assert ci.build_argument("CCSH_VERSION") == version


@then("act will run the job on the image just built")
def runs_on_image(ci, result):
    tag = re.search(r"--tag (\S+)", ci.calls("docker build")[-1]).group(1)
    assert f"--platform ubuntu-latest={tag}" in ci.calls("act")[-1]


@then("act will not pull an image")
def no_pull(ci):
    assert "--pull=false" in ci.calls("act")[-1]


@then("the run will fail")
def run_fails(result):
    assert result.returncode != 0


@then("act will not be started")
def no_act(ci):
    assert ci.calls("act") == []


@then("ccsh will not be installed again")
def not_installed(ci, result):
    assert result.returncode == 0, result.stderr
    assert ci.calls("npm") == []


@then(parsers.parse("ccsh {version} will be installed"))
def installed(ci, version):
    assert ci.calls("npm") == [f"npm install --global codecharta-analysis@{version}"]


# act sets ACT; its image holds the system packages, which --with-deps would look up again.
@pytest.mark.parametrize("act, options", [("true", ""), ("", " --with-deps")])
def test_browser_packages_are_installed_outside_act_only(ci, act, options):
    step = re.search(r"run: (.*playwright install.*)", (ci.repo / CI).read_text()).group(1)
    fake(ci.bin, "npx", NOTE)

    assert ci.run(["env", f"ACT={act}", "bash", "-e", "-c", step], "/usr/bin:/bin").returncode == 0
    assert ci.calls("npx") == [f"npx --no-install playwright install{options} chromium"]


@pytest.mark.parametrize("name", [".githooks/checks.sh", "README.md"])
def test_install_hints_name_the_ccsh_version_of_ci(name):
    versions = r"codecharta-analysis@([\d.]+)"
    pinned = set(re.findall(versions, (ROOT / CI).read_text()))

    assert set(re.findall(versions, (ROOT / name).read_text())) == pinned
