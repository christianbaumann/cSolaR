import os
import shutil
import subprocess
from pathlib import Path

import pytest

HOOK = Path(__file__).parents[2] / ".githooks" / "pre-commit"
# Stand-ins that only name the check the hook selected.
FAKE_CHECKS = "".join(
    f"check_{name}() {{ echo {name}; }}\n" for name in ("limits", "python", "php", "js")
)
ENV = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}


def run(repo, *command):
    return subprocess.run(command, cwd=repo, env=ENV, capture_output=True, text=True, timeout=10)


def git(repo, *args):
    identity = ("-c", "user.name=t", "-c", "user.email=t@example.org")
    result = run(repo, "git", *identity, "-c", "core.hooksPath=none", *args)
    assert result.returncode == 0, result.stderr


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    (tmp_path / ".githooks").mkdir()
    shutil.copy(HOOK, tmp_path / ".githooks")
    (tmp_path / ".githooks" / "checks.sh").write_text(FAKE_CHECKS)
    return tmp_path


def stage(repo, name, content="one\n"):
    (repo / name).write_text(content)
    git(repo, "add", name)


def pre_commit(repo):
    return run(repo, ".githooks/pre-commit")


@pytest.mark.parametrize("name", ["a.js", "a.mjs", "a.cjs"])
def test_javascript_is_checked(repo, name):
    stage(repo, name)

    assert pre_commit(repo).stdout.split() == ["limits", "js"]


def test_changing_the_hook_runs_its_tests(repo):
    git(repo, "add", ".githooks/pre-commit")

    assert pre_commit(repo).stdout.split() == ["python"]


def test_renaming_a_source_file_away_runs_its_checks(repo):
    stage(repo, "a.php")
    git(repo, "commit", "-qm", "add")
    git(repo, "mv", "a.php", "a.txt")

    assert "php" in pre_commit(repo).stdout.split()


def test_partially_staged_file_is_rejected(repo):
    stage(repo, "a.py")
    (repo / "a.py").write_text("two\n")

    result = pre_commit(repo)

    assert result.returncode == 1
    assert "a.py" in result.stderr


def test_unstaged_changes_of_unchecked_files_are_allowed(repo):
    stage(repo, "a.md")
    (repo / "a.md").write_text("two\n")

    assert pre_commit(repo).returncode == 0
