import json
import os
import shutil
import subprocess

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tests.python.gate_repo import Gate
from tests.python.portal import set_password
from tests.python.website import ROOT, connect, database_name, reset_tables, rows

scenarios("../../features/test_isolation.feature")

SUITES = {"pytest": "pytest", "PHPUnit": "phpunit", "browser": "e2e"}
PHP_CLASS = "require 'tests/php/Db/TestDatabase.php'; use cSolaR\\Tests\\Db\\TestDatabase;"
ENV = {key: value for key, value in os.environ.items() if not key.startswith(("CSOLAR_", "GIT_"))}


def output(command, cwd=ROOT, **env):
    result = subprocess.run(
        command, cwd=cwd, env=ENV | env, capture_output=True, text=True, timeout=60
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout.strip()


def php(code, *arguments, **options):
    return output(["php", "-r", f"{PHP_CLASS} {code}", "--", *map(str, arguments)], **options)


def node(script, *arguments, **env):
    command = ["node", "--input-type=module", "-e", script, *map(str, arguments)]
    return output(command, **env)


def python(code, cwd=ROOT, **env):
    return output(
        ["uv", "run", "--locked", "--project", str(ROOT), "python", "-c", code], cwd, **env
    )


def browser_setup(**env):
    """Suite and web port as playwright.config.js sets them up."""
    script = (
        "const { default: config } = await import('./playwright.config.js');"
        "console.log(JSON.stringify([process.env.CSOLAR_SUITE, config.webServer.port]));"
    )
    return json.loads(node(script, **env).splitlines()[-1])


def web_port(checkout):
    script = (
        "const { webPort } = await import('./tests/e2e/checkout.js');"
        "console.log(webPort(process.argv[1]));"
    )
    return int(node(script, checkout))


@pytest.fixture
def seen():
    return {}


@given(parsers.parse('the repository had been checked out at "{path}"'))
def checked_out_at(seen, path):
    seen["path"] = path


@when(parsers.parse("the {suite} suite picks its database"))
def picks_database(seen, suite):
    if suite == "PHPUnit":
        seen["name"] = php("echo TestDatabase::name($argv[1]);", seen["path"])
        return
    marked = browser_setup()[0] if suite == "browser" else "pytest"
    seen["name"] = database_name(marked, seen["path"])


@then(parsers.parse('the database will be "{database}"'))
def database_is(seen, database):
    assert seen["name"] == database


@given("a checkout had been opened through a symbolic link")
def linked_checkout(seen, tmp_path):
    seen["link"] = tmp_path / "link"
    seen["link"].symlink_to(ROOT)


@when("Python and PHP each name its database")
def both_name_it(seen):
    link = seen["link"]
    code = (
        f"import sys; sys.path.insert(0, {str(link)!r});"
        "from tests.python.website import database_name; print(database_name('pytest'))"
    )
    seen["python"] = python(code, cwd=link.parent)
    seen["php"] = php("echo TestDatabase::name(TestDatabase::checkout());", cwd=link)


@then("both names will carry the same hash")
def same_hash(seen):
    assert seen["python"] == database_name("pytest")
    assert seen["php"] == database_name("phpunit")


@given("two checkouts had been made at different paths")
def two_checkouts(seen):
    seen["paths"] = ["/home/anna/cSolaR", "/home/anna/cSolaR-layouts"]


@when("each prepares its browser tests")
def each_prepares(seen):
    seen["ports"] = [web_port(path) for path in seen["paths"]]
    seen["here"] = browser_setup()[1], web_port(ROOT)


@then("their web ports will differ")
def ports_differ(seen):
    first, second = seen["ports"]
    assert first != second
    assert all(20000 <= port < 30000 for port in seen["ports"])
    assert seen["here"][0] == seen["here"][1]


@given(parsers.parse("CSOLAR_WEB_PORT had been set to {port:d}"))
def chosen_web_port(seen, port):
    seen["chosen"] = port


@when("the browser tests are prepared")
def prepared(seen):
    seen["served"] = browser_setup(CSOLAR_WEB_PORT=str(seen["chosen"]))[1]


@then(parsers.parse("the website will be served on port {port:d}"))
def served_on(seen, port):
    assert seen["served"] == port


@pytest.fixture
def scratch(tmp_path):
    """Databases of a checkout of its own, so that no running suite loses one."""
    yield tmp_path.resolve()
    database = connect()
    for suite in SUITES.values():
        rows(database, f"DROP DATABASE IF EXISTS {database_name(suite, tmp_path.resolve())}")
    database.close()


@given(parsers.parse("the {suite} database of this checkout had not existed"))
def no_database(seen, scratch, database, suite):
    seen["name"] = database_name(SUITES[suite], scratch)
    assert not rows(database, "SHOW DATABASES LIKE %s", seen["name"])


@when(parsers.parse("the {suite} suite connects to its database"))
def connects(seen, scratch, suite):
    if suite == "PHPUnit":
        code = "TestDatabase::create(TestDatabase::settings($argv[1]));"
        php(code, scratch)
    else:
        connect(seen["name"]).close()


@then("the test user will be able to create tables in it")
def creates_tables(seen):
    database = connect(seen["name"])
    rows(database, "CREATE TABLE probe (id INT)")
    assert rows(database, "SHOW TABLES") == [("probe",)]
    database.close()


def copy_of_the_tests(directory):
    """A checkout with the PHPUnit suite, so that the running suites keep their databases."""
    for part in ("tests/php", "web/src"):
        shutil.copytree(ROOT / part, directory / part)
    shutil.copy(ROOT / "phpunit.xml", directory)
    (directory / "vendor").symlink_to(ROOT / "vendor")
    shutil.copytree(ROOT / "web/sql", directory / "web/sql")


@given(
    parsers.parse('the pytest database had held the account "{name}"'),
    target_fixture="pytest_database",
)
def holds_account(scratch, name):
    database = connect(database_name("pytest", scratch))
    reset_tables(database)
    set_password(database, name)
    yield database
    database.close()


@when("the PHPUnit suite empties its tables")
def phpunit_empties(scratch):
    copy_of_the_tests(scratch)
    output(["vendor/bin/phpunit", "tests/php/Db/SqlPreferencesTest.php"], scratch)


@then(parsers.parse('the pytest database will still hold the account "{name}"'))
def still_holds(pytest_database, name):
    assert rows(pytest_database, "SELECT name FROM users") == [(name,)]


@given(parsers.parse("CSOLAR_DB_PORT had been set to {port}"))
def chosen_database_port(seen, port):
    seen["env"] = {} if port == "nothing" else {"CSOLAR_DB_PORT": port}


@when(parsers.parse("{language} reads the database settings"))
def reads_settings(seen, language):
    if language == "PHP":
        dsn = php("echo TestDatabase::settings()['db_dsn'];", **seen["env"])
        seen["port"] = int(dsn.split("port=")[1].split(";")[0])
        return
    code = "from tests.python.website import DATABASE; print(DATABASE['port'])"
    seen["port"] = int(python(code, **seen["env"]))


@then(parsers.parse("it will connect to port {port:d}"))
def connects_to(seen, port):
    assert seen["port"] == port


@given("the local database had been running")
def running_database(seen, tmp_path):
    """A repository with the gate script, beside stand-ins for Docker and act."""
    gate = Gate(tmp_path)
    gate.fake_tool("docker", f'echo "$*" >>{tmp_path}/docker.log\necho running\n')
    gate.fake_tool("act", f'printf "%s\\n" "$@" >{tmp_path}/act.log\n')
    seen.update(gate=gate, logs=tmp_path)


@when("the PR gate runs")
def gate_runs(seen):
    result = seen["gate"].pull_request_gate()
    assert result.returncode == 0, result.stderr


@then("the local database will not have been stopped")
def not_stopped(seen):
    log = seen["logs"] / "docker.log"
    assert not log.exists() or "stop" not in log.read_text()


@then("the CI job will have been given other database and web ports")
def other_ports(seen):
    arguments = (seen["logs"] / "act.log").read_text().split()
    variables = dict(pair.split("=") for pair in arguments if pair.startswith("CSOLAR_"))
    assert variables["CSOLAR_DB_PORT"] not in ("33060", "")
    assert variables["CSOLAR_WEB_PORT"] not in ("8765", "")
    workflow = (ROOT / ".github/workflows/ci.yml").read_text()
    assert "${{ vars.CSOLAR_DB_PORT || 33060 }}:3306" in workflow
