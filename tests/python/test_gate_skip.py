import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tests.python.gate_repo import CHECKS, FIRST, PAGE, Gate

scenarios("../../features/gate_skip.feature")

MID_RUN_COMMIT = (
    "echo two >web/public/index.php &&"
    " git -c user.name=t -c user.email=t@example.org commit -qam during"
)


@pytest.fixture
def gate(tmp_path):
    return Gate(tmp_path)


@pytest.fixture
def context():
    """What a Given step leaves for the When step."""
    return {}


def passed(result):
    assert result.returncode == 0, result.stderr
    assert result.checks[:2] == FIRST
    assert sorted(result.checks) == sorted(CHECKS)


@given("a commit had passed every check on push")
def passed_push(gate):
    passed(gate.push())


@given("Docker and the database had been stopped")
def stopped_services(context):
    context["env"] = {"FAILING_CHECK": "all"}


@given(parsers.parse('a commit changing only "{name}" had been added'))
def added_commit(gate, name):
    gate.commit(name)


@given(parsers.parse('the file "{name}" had been edited, not committed'))
def edited_file(gate, name):
    gate.write(name)


@given(parsers.parse('the file "{name}" had been created, not tracked'))
def untracked_file(gate, name):
    gate.write(f"{name}.new")


@given("a check had failed on the push of a commit")
def failed_push(gate):
    assert gate.push(FAILING_CHECK="python").returncode != 0


@given("a new commit had been made while the checks of a push ran")
def commit_during_checks(gate):
    passed(gate.push(DURING_CHECKS=MID_RUN_COMMIT))


@given("a commit had passed every check on push in a task worktree")
def passed_in_task_worktree(gate, context):
    context["feature"] = gate.worktree("feature")
    passed(gate.push(gate.worktree("task")))


@given("a commit had passed the pull request gate")
def passed_pull_request_gate(gate):
    result = gate.pull_request_gate()
    assert result.returncode == 0, result.stderr


@given("a forced run of that commit had failed")
def failed_forced_run(gate):
    assert gate.push(CSOLAR_FULL="1", FAILING_CHECK="python").returncode != 0


@given("a forced run of that commit had been killed")
def killed_forced_run(gate):
    result = gate.push(CSOLAR_FULL="1", DURING_CHECKS="kill -9 $$")

    assert result.returncode != 0
    assert result.checks == ["limits"]


@given("a forced run with an uncommitted change had failed")
def failed_forced_run_on_edits(gate):
    gate.write(PAGE)
    failed_forced_run(gate)


@given("the change had been undone")
def undone_change(gate):
    gate.git("checkout", "--", PAGE)


@given("the pull request gate had failed on that commit")
def failed_pull_request_gate(gate):
    assert gate.pull_request_gate(ACT_STATUS="1").returncode != 0


@given("a forced run of that commit had passed")
def passed_forced_run(gate):
    passed(gate.push(CSOLAR_FULL="1"))


@when("the same commit is pushed again", target_fixture="result")
@when("that commit is pushed", target_fixture="result")
@when("the branch is pushed", target_fixture="result")
def pushed(gate, context):
    return gate.push(**context.get("env", {}))


@when("the branch is pushed twice", target_fixture="results")
def pushed_twice(gate):
    return [gate.push(), gate.push()]


@when("the same commit is pushed from the feature worktree", target_fixture="result")
def pushed_from_feature(gate, context):
    return gate.push(context["feature"])


@when("the commit is pushed with CSOLAR_FULL=1", target_fixture="result")
def forced_push(gate):
    return gate.push(CSOLAR_FULL="1")


@when("the pull request gate is run on that commit", target_fixture="result")
def run_pull_request_gate(gate):
    return gate.pull_request_gate()


@then("no check will run")
def no_check(result):
    assert result.returncode == 0, result.stderr
    assert result.checks == []


@then("the push will succeed")
def push_succeeded(result):
    assert result.returncode == 0, result.stderr


@then("the message will say that this state already passed")
def skip_message(result):
    assert "the checked-out state already passed" in result.stderr


@then("every check will run")
def every_check(result):
    passed(result)


@then("every check will run both times")
def every_check_twice(results):
    for result in results:
        passed(result)


@then("the CI job will run")
def ci_job(result):
    assert result.returncode == 0, result.stderr
    assert result.checks == ["act"]


def test_uncommitted_work_records_nothing(gate):
    gate.write(PAGE)
    passed(gate.push())
    gate.git("checkout", "--", PAGE)

    passed(gate.push())


def test_a_file_left_by_the_checks_records_nothing(gate):
    passed(gate.push(DURING_CHECKS="echo >left.txt"))
    (gate.repo / "left.txt").unlink()

    passed(gate.push())


def test_edits_undone_during_the_checks_record_nothing(gate):
    gate.write(PAGE)
    passed(gate.push(DURING_CHECKS=f"git checkout -q -- {PAGE}"))

    passed(gate.push())


def test_without_a_key_nothing_is_skipped(gate):
    gate.fake_tool("awk", "exit 1\n")
    passed(gate.push())
    gate.commit(PAGE, "other\n")

    passed(gate.push())


def test_uncommitted_documents_do_not_force_a_run(gate):
    passed(gate.push())
    gate.write("notes.md")
    gate.write(".agents/changes/demo/notes.txt")

    assert gate.push().checks == []


def test_a_failed_pull_request_gate_records_nothing(gate):
    assert gate.pull_request_gate(ACT_STATUS="1").returncode != 0

    passed(gate.push())


def test_an_interrupted_pull_request_gate_takes_the_pass_back(gate):
    passed(gate.push())
    gate.fake_tool("act", "kill -TERM $PPID\n")
    assert gate.pull_request_gate().returncode != 0

    passed(gate.push())


def test_the_pull_request_gate_records_the_commit_not_the_edits(gate):
    gate.write(PAGE)
    assert gate.pull_request_gate().returncode == 0
    gate.git("checkout", "--", PAGE)

    assert gate.push().checks == []
