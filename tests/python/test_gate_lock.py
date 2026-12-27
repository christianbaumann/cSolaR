import contextlib
import fcntl

import pytest
from pytest_bdd import given, scenarios, then, when

from tests.python.gate_repo import CHECKS, FIRST, Gate

scenarios("../../features/gate_lock.feature")

# Holds a run inside its first check until the test lets it go, for 10 seconds at most.
HELD = (
    "echo >../inside; n=0; until [ -e ../release ] || [ $n = 100 ]; do n=$((n+1)); sleep 0.1; done"
)
# Each run notes itself and goes on only once the other has: runs one after the other fail.
MEETING = (
    "echo >>../met; n=0; until [ $(wc -l <../met) -ge 2 ]; do"
    " n=$((n+1)); [ $n -lt 100 ] || exit 1; sleep 0.1; done"
)
LEFT_BEHIND = "limited 5 sh -c 'sleep 30 >/dev/null 2>&1 & echo $! >../left'"


@pytest.fixture
def gate(tmp_path):
    gate = Gate(tmp_path)
    yield gate
    gate.stop()


@pytest.fixture
def context():
    """What a step leaves for a later one."""
    return {}


def passed(result):
    assert result.returncode == 0, result.stderr
    assert result.checks[:2] == FIRST
    assert sorted(result.checks) == sorted(CHECKS)


@pytest.fixture
def held_lock(gate):
    """Takes a lock file the way lockf does, until the test ends."""
    with contextlib.ExitStack() as files:

        def hold(option, name):
            folder = gate.git("rev-parse", "--path-format=absolute", option).strip()
            file = files.enter_context(open(f"{folder}/{name}", "w"))
            fcntl.flock(file, fcntl.LOCK_EX)

        yield hold


@given("two checkouts of the repository")
def two_checkouts(gate, context):
    context["checkouts"] = [gate.worktree("feature"), gate.worktree("task")]


@given("the checks of a push were running")
def running_checks(gate, context):
    context["first"] = gate.start_push(DURING_CHECKS=HELD)
    gate.wait_for(lambda: (gate.repo.parent / "inside").exists())


@given("a commit had passed every check on push")
def passed_push(gate):
    passed(gate.push())


@given("another run had held the lock of the checkout")
def lock_taken(held_lock):
    held_lock("--git-dir", "gate.lock")


@given("the old lock of all checkouts had been held around the push")
def old_lock_taken(held_lock):
    held_lock("--git-common-dir", "tests.lock")


@given("a check had left a process running")
def process_left(gate):
    passed(gate.push(DURING_CHECKS=LEFT_BEHIND))


@when("both push while the checks of the other are running", target_fixture="results")
def both_push(gate, context):
    pushes = [gate.start_push(folder, DURING_CHECKS=MEETING) for folder in context["checkouts"]]
    return [push.result() for push in pushes]


@when("a forced push is started in the same checkout")
def start_forced_push(gate, context):
    context["second"] = gate.start_push(CSOLAR_FULL="1")


@when("the same commit is pushed again in the same checkout")
def start_second_push(gate, context):
    context["second"] = gate.start_push()


@when("the same commit is pushed again", target_fixture="result")
@when("the branch is pushed", target_fixture="result")
def pushed(gate):
    return gate.push()


@when("a forced push is made in the same checkout", target_fixture="result")
def forced_push(gate):
    return gate.push(CSOLAR_FULL="1")


@then("every check will run in both")
def every_check_in_both(results):
    for result in results:
        passed(result)


@then("it will say that it is waiting")
def says_waiting(gate, context):
    gate.wait_for(lambda: "waiting for another run" in context["second"].errors())


@then("it will run no check until the first push has ended")
def nothing_yet(gate, context):
    assert context["second"].checks() == []
    (gate.repo.parent / "release").touch()
    passed(context["first"].result())


@then("every check will run after that")
def every_check_after(context):
    passed(context["second"].result())


@then("it will run no check at all")
def no_check_at_all(gate, context):
    (gate.repo.parent / "release").touch()
    passed(context["first"].result())
    second = context["second"].result()
    assert second.returncode == 0, second.stderr
    assert second.checks == []


@then("no check will run")
def no_check(result):
    assert result.checks == []


@then("the push will succeed")
def push_succeeded(result):
    assert result.returncode == 0, result.stderr


@then("every check will run")
def every_check(result):
    passed(result)
