import fcntl
import os
import signal
import subprocess
import time
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tests.python.gate_repo import CHECKS, FIRST, GROUPS, Gate

scenarios("../../features/gate_parallel.feature")

# Code a fake check runs, its name in $1. $MARKS is a folder of the test.
FOR_GROUPS = "case $1 in python|php|js|e2e) {} ;; esac"
# Succeeds only when all four groups are there within five seconds.
MEET = FOR_GROUPS.format(
    ': >"$MARKS/$1"; for i in $(seq 50); do [ "$(ls "$MARKS" | wc -l)" -eq 4 ] && break;'
    ' sleep 0.1; done; [ "$(ls "$MARKS" | wc -l)" -eq 4 ]'
)
TAKING_TURNS = FOR_GROUPS.format('echo "$1 one"; sleep 0.3; echo "$1 two" >&2')
# Fails a group that has the descriptor of the lock open.
NO_LOCK = FOR_GROUPS.format("! { true >&9; } 2>/dev/null")
PYTHON_FAILS = (
    'case $1 in python) echo "python broke"; false ;; php|js|e2e) sleep 0.5; : >"$MARKS/$1" ;; esac'
)
TWO_FAIL = 'case $1 in python|e2e) echo "$1 broke"; false ;; esac'
# The tool notes its process id, then runs until something stops it.
TOOL = """sh -c '{} echo $$ >"$MARKS/$1.tmp"; mv "$MARKS/$1.tmp" "$MARKS/$1.pid"; {}' sh "$1\""""
BUSY = FOR_GROUPS.format(TOOL.format("", "exec sleep 60;"))
ENDS_WELL = FOR_GROUPS.format(
    TOOL.format('trap "exit 0" INT;', "while :; do sleep 0.1; done;") + ' && : >"$MARKS/$1.next"'
)
DEAF = FOR_GROUPS.format(TOOL.format('trap "" INT;', "exec sleep 60;"))


@pytest.fixture
def gate(tmp_path):
    return Gate(tmp_path)


@pytest.fixture
def marks(tmp_path):
    folder = tmp_path / "marks"
    folder.mkdir()
    yield folder
    for pid in running(folder):
        os.kill(pid, signal.SIGKILL)


@pytest.fixture
def env(marks):
    """What the Given steps set for the push."""
    return {"MARKS": str(marks)}


def alive(pid):
    """A zombie is dead: under act nothing reaps the orphans of a killed group."""
    state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True)
    return state.stdout.strip()[:1] not in ("", "Z")


def running(marks):
    pids = [int(path.read_text()) for path in marks.glob("*.pid")]
    return [pid for pid in pids if alive(pid)]


def wait_for(condition):
    deadline = time.monotonic() + 10
    while not condition():
        assert time.monotonic() < deadline
        time.sleep(0.05)


@given("every group had written two lines, taking turns with the others")
def two_lines(env):
    env["IN_CHECK"] = TAKING_TURNS


@given("the Python tests had failed at once, with a message")
def python_fails(env):
    env["IN_CHECK"] = PYTHON_FAILS


@given("the other groups had taken longer")
def others_take_longer(env):
    """Part of the code above."""


@given("the Python and the browser tests had failed, each with a message")
def two_fail(env):
    env["IN_CHECK"] = TWO_FAIL


@given("the limits had not been met")
def limits_fail(env):
    env["FAILING_CHECK"] = "limits"


def busy_push(gate, env, code):
    """A push in a process group of its own, as a terminal starts it."""
    push = subprocess.Popen(
        ["git", "push", str(gate.remote), "HEAD:refs/heads/busy"],
        cwd=gate.repo,
        env=gate.env | env | {"IN_CHECK": code, "GRACE": "2"},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    wait_for(lambda: len(list(Path(env["MARKS"]).glob("*.pid"))) == len(GROUPS))
    return push


@given("every group had been busy with a push", target_fixture="push")
def busy(gate, env):
    return busy_push(gate, env, BUSY)


@given(
    "a group had been busy with a tool that ends successfully when interrupted",
    target_fixture="push",
)
def busy_ending_well(gate, env):
    return busy_push(gate, env, ENDS_WELL)


@given("a group had been busy with a tool that ignores the interrupt", target_fixture="push")
def busy_deaf(gate, env):
    return busy_push(gate, env, DEAF)


@when("a commit is pushed", target_fixture="result")
def pushed_meeting(gate, env):
    return gate.push(**env, IN_CHECK=MEET)


@when("a commit is pushed by groups that refuse to hold the lock", target_fixture="result")
def pushed_without_lock(gate, env):
    return gate.push(**env, IN_CHECK=NO_LOCK)


@when("the commit is pushed", target_fixture="result")
def pushed(gate, env):
    return gate.push(**env)


@when("the push is interrupted with Ctrl-C")
def interrupted(push):
    os.killpg(push.pid, signal.SIGINT)
    # Returns once the hook has ended too: it holds the output open.
    push.communicate(timeout=15)


@then("the limits and the hosting image will have been checked first")
def first_checks(result):
    assert result.checks[:2] == FIRST


@then("every group will have been running at the same time")
def all_met(result):
    assert sorted(result.checks) == sorted(CHECKS), result.stdout + result.stderr


@then("the push will succeed")
def succeeded(result):
    assert result.returncode == 0, result.stdout + result.stderr


@then("the push will fail")
def failed(result):
    assert result.returncode != 0


@then("the two lines of each group will be printed together")
def printed_together(result):
    for name in GROUPS:
        assert f"{name} one\n{name} two\n" in result.stdout + result.stderr


@then("the message of the Python tests will be printed")
def python_message(result):
    assert "python broke" in result.stdout + result.stderr


@then("every other group will have ended")
def others_ended(marks):
    assert sorted(path.name for path in marks.iterdir()) == ["e2e", "js", "php"]


@then("both messages will be printed")
def both_messages(result):
    output = result.stdout + result.stderr
    assert "python broke" in output
    assert "e2e broke" in output


@then(parsers.parse('the failed groups "{names}" will be named'))
def groups_named(result, names):
    assert f"pre-push: failed: {names}\n" in result.stderr


@then("no group will have been started")
def none_started(result):
    assert result.checks == ["limits"]


@then("no process of the push will be left")
def nothing_left(marks):
    # A killed process takes a moment to die.
    wait_for(lambda: not running(marks))


@then("the lock of the checkout will be free")
def lock_free(gate):
    with open(gate.repo / ".git/gate.lock") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)


@then("the next push will run every check")
def nothing_recorded(gate):
    assert sorted(gate.push().checks) == sorted(CHECKS)


@then("the group will not go on to its next tool")
def no_next_tool(marks):
    assert running(marks) == []
    assert list(marks.glob("*.next")) == []
