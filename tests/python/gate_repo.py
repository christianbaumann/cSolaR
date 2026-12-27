"""A temporary repository with the real gate scripts and fake checks and tools."""

import contextlib
import os
import shutil
import signal
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).parents[2]
FIRST = ["limits", "hosting_image"]
# Run side by side, so they note themselves in any order.
GROUPS = ["python", "php", "js", "e2e"]
CHECKS = FIRST + GROUPS
# The workflow is here because ci-local.sh reads the ccsh version of its image from it.
SCRIPTS = [
    ".githooks/pre-push",
    ".githooks/green.sh",
    "tools/ci-local.sh",
    ".github/workflows/ci.yml",
]
PAGE = "web/public/index.php"
# Appended to the real checks.sh: each check only notes that it ran.
FAKE_CHECKS = """
grace=${GRACE-$grace}
run_check() {
  echo "$1" >>"$CHECK_LOG"
  if [ "$1" = limits ]; then eval "${DURING_CHECKS-}"; fi
  eval "${IN_CHECK-}" || return 1
  [ "${FAILING_CHECK-}" != "$1" ] && [ "${FAILING_CHECK-}" != all ]
}
""" + "".join(f"check_{name}() {{ run_check {name}; }}\n" for name in CHECKS)
# lockf is missing on Linux; docker reports no running database; node names a version.
FAKE_TOOLS = {
    "lockf": 'shift 2\nexec "$@"\n',
    "docker": "exit 0\n",
    "node": "echo 1.0.0\n",
    "act": 'echo act >>"$CHECK_LOG"\nexit "${ACT_STATUS-0}"\n',
}
KEPT = {
    key: value
    for key, value in os.environ.items()
    if not key.startswith(("GIT_", "CSOLAR_")) or key == "GIT_EXEC_PATH"
}


def _spawn(command, folder, env, stderr):
    with stderr.open("w") as errors:
        return subprocess.Popen(
            command,
            cwd=folder,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=errors,
            start_new_session=True,
        )


class Push:
    """A push that runs beside the test, with a check log of its own."""

    def __init__(self, gate, folder, env):
        self.log = gate.log.with_name(f"checks-{gate.pushes}.log")
        self.stderr = gate.log.with_name(f"errors-{gate.pushes}.log")
        self.log.touch()
        env = gate.env | env | {"CHECK_LOG": str(self.log)}
        self.process = _spawn(gate.push_command(), folder, env, self.stderr)

    def checks(self):
        return self.log.read_text().split()

    def errors(self):
        return self.stderr.read_text()

    def result(self):
        code = self.process.wait(timeout=20)
        result = subprocess.CompletedProcess(self.process.args, code, stderr=self.errors())
        result.checks = self.checks()
        return result


class Gate:
    def __init__(self, base):
        self.repo = base / "repository"
        self.log = base / "checks.log"
        self.remote = base / "remote.git"
        self.tools = base / "tools"
        self.env = KEPT | {"CHECK_LOG": str(self.log), "PATH": f"{self.tools}:{os.environ['PATH']}"}
        self.pushes = 0
        self.started = []
        self._install_tools()
        self._create()

    def _install_tools(self):
        self.tools.mkdir()
        for name, body in FAKE_TOOLS.items():
            self.fake_tool(name, body)

    def fake_tool(self, name, body):
        """Puts a shell script in front of the real tool of that name."""
        tool = self.tools / name
        tool.write_text("#!/bin/sh\n" + body)
        tool.chmod(0o755)

    def _create(self):
        self.run(self.repo.parent, "git", "init", "-q", "--bare", str(self.remote))
        self.run(self.repo.parent, "git", "init", "-q", str(self.repo))
        for script in SCRIPTS:
            (self.repo / script).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / script, self.repo / script)
        checks = (ROOT / ".githooks/checks.sh").read_text()
        (self.repo / ".githooks/checks.sh").write_text(checks + FAKE_CHECKS)
        self.git("config", "core.hooksPath", ".githooks")
        self.commit(PAGE, "first\n")

    def run(self, folder, *command, **env):
        return subprocess.run(
            command, cwd=folder, env=self.env | env, capture_output=True, text=True, timeout=20
        )

    def git(self, *args, folder=None):
        result = self.run(folder or self.repo, "git", *args)
        assert result.returncode == 0, result.stderr
        return result.stdout

    def write(self, name, content="changed\n"):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def commit(self, name, content="committed\n"):
        self.write(name, content)
        self.git("add", "-A")
        identity = ("-c", "user.name=t", "-c", "user.email=t@example.org")
        self.git(*identity, "commit", "-qm", name)

    def _record(self, folder, *command, **env):
        """Runs a gate and returns its result with the checks it started."""
        self.log.write_text("")
        result = self.run(folder, *command, **env)
        result.checks = self.log.read_text().split()
        return result

    def push(self, folder=None, **env):
        self.pushes += 1
        return self._record(folder or self.repo, *self.push_command(), **env)

    def push_command(self):
        """A push of the checked-out commit to a branch of its own."""
        return ("git", "push", str(self.remote), f"HEAD:refs/heads/push-{self.pushes}")

    def pull_request_gate(self, **env):
        return self._record(self.repo, "tools/ci-local.sh", **env)

    def start_push(self, folder=None, **env):
        self.pushes += 1
        push = Push(self, folder or self.repo, env)
        self.started.append(push)
        return push

    def wait_for(self, condition):
        end = time.monotonic() + 10
        while not condition():
            assert time.monotonic() < end, [push.errors() for push in self.started]
            time.sleep(0.05)

    def stop(self):
        """Ends what a failed test left running."""
        for push in self.started:
            if push.process.poll() is None:
                os.killpg(push.process.pid, signal.SIGKILL)
                push.process.wait()
        left = self.repo.parent / "left"
        if left.exists():
            with contextlib.suppress(ProcessLookupError):
                os.kill(int(left.read_text()), signal.SIGKILL)

    def worktree(self, name):
        folder = self.repo.parent / name
        self.git("worktree", "add", "-q", "--detach", str(folder))
        return folder
