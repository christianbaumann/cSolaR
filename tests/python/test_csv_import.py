import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from pytest_bdd import given, parsers, scenarios, then, when

from tests.python import csv_exports as exports
from tests.python.fake_home import OK, Fake
from tools.csv_import.main import main

scenarios("../../features/csv_import.feature")

SCHEMA = json.loads((Path(__file__).parents[2] / "contract/ingest.schema.json").read_text())


@pytest.fixture
def folder(tmp_path):
    path = tmp_path / "csv"
    path.mkdir()
    return path


@pytest.fixture
def website():
    fake = Fake(OK)
    yield fake
    fake.stop()
    for payload in bodies(fake):
        Draft202012Validator(SCHEMA).validate(payload)


@pytest.fixture
def run():
    """Exit code, output and errors of the import."""
    return {}


def bodies(website):
    return [json.loads(request[3]) for request in website.requests]


def received(website, part):
    key = "date" if part == "days" else "time"
    return {entry[key]: entry for body in bodies(website) for entry in body.get(part, [])}


def import_with(run, capsys, *arguments):
    run["code"] = main([str(argument) for argument in arguments])
    run["out"], run["err"] = capsys.readouterr()


@given(parsers.parse('a power export had held PV 2.5 kW and grid -1.2 kW at "{at}"'))
def pv_and_grid(folder, at):
    exports.power(folder, "Leistung-1.csv", (at, {"PV Gesamt": "2.5", "Netz": "-1.2"}))


@given("a power export had held a row without external power")
def no_external(folder):
    exports.power(folder, "Leistung-1.csv", exports.pv("01.06.2025 12:00", 2))


@given(parsers.parse('"{name}" had held power rows of "{day}"'))
def misnamed(folder, name, day):
    exports.power(folder, name, exports.pv(f"{day} 12:00", 1), exports.pv(f"{day} 12:05", 1))


@given(parsers.parse('"{name}" had held PV {kw:d} kW at "{at}"'))
def named_export(folder, name, kw, at):
    exports.power(folder, name, exports.pv(at, kw))


@given(parsers.parse('a power export had held PV {kw:d} kW at "{at}"'))
def one_row(folder, kw, at):
    exports.power(folder, "Leistung-1.csv", exports.pv(at, kw))


@given(parsers.parse('a power export had held PV 1 kW and then 2 kW at "{at}"'))
def two_rows(folder, at):
    exports.power(folder, "Leistung-1.csv", exports.pv(at, 1), exports.pv(at, 2))


@given(
    parsers.parse('a power export had held 1 kW at "{day} 02:00" and, an hour of rows later, 2 kW')
)
def autumn(folder, day):
    between = [exports.pv(f"{day} 02:{minute:02}", 0) for minute in range(5, 60, 5)]
    rows = [exports.pv(f"{day} 02:00", 1), *between, exports.pv(f"{day} 02:00", 2)]
    exports.power(folder, "Leistung-1.csv", *rows)


@given(parsers.parse('a daily export had held PV 30.5 and feed-in 12 for "{day}"'))
def one_day(folder, day):
    cells = {"PV Erzeugung": "30.5", "Netzeinspeisung": "12"}
    exports.daily(folder, "Energie-1.csv", (day, cells))


@given(parsers.parse('"{name}" had held an unknown header'))
def unknown_header(folder, name):
    exports.write(folder, name, ("Strom",), [])


@given(parsers.parse('power exports had held rows of "{first}" and "{second}"'))
def two_days(folder, first, second):
    exports.power(folder, "Leistung-1.csv", exports.pv(f"{first} 12:00", 1))
    exports.power(folder, "Leistung-2.csv", exports.pv(f"{second} 12:00", 1))


@given("the website had refused the token")
def refused(website):
    website.status, website.body = 401, {"error": "unauthorised"}


@pytest.fixture
def config(website, tmp_path):
    path = tmp_path / "config.toml"
    path.write_text(f'[website]\nurl = "{website.url}"\ntoken = "website-secret"\n')
    return path


@when("the exports are imported")
def imported(folder, config, run, capsys):
    import_with(run, capsys, folder, "--config", config)


@when("the exports are imported as a dry run")
def dry_run(folder, run, capsys, tmp_path):
    import_with(run, capsys, folder, "--dry-run", tmp_path / "payloads")


@then(parsers.parse('the website will receive for "{at}" pv {pv:d} and grid {grid:d}'))
def pv_grid_received(website, at, pv, grid):
    assert received(website, "buckets")[at] == {"time": at, "pv": pv, "grid": grid}


@then(parsers.parse('the website will receive for "{at}" pv {pv:d}'))
def pv_received(website, at, pv):
    assert received(website, "buckets")[at]["pv"] == pv


@then("the website will receive that interval without external power")
def without_external(website):
    [bucket] = received(website, "buckets").values()
    assert set(bucket) == {"time", "pv"}


@then(parsers.parse('the website will receive intervals of "{day}" only'))
def only_day(website, day):
    assert {at[:10] for at in received(website, "buckets")} == {day}


@then(parsers.parse("the summary will report {count:d} conflicting interval"))
def conflicts(run, count):
    assert f"conflicting intervals: {count}\n" in run["out"]


@then(
    parsers.parse(
        'the website will receive for the day "{day}" pv_kwh {pv:f} and feed_in_kwh {feed:d}'
    )
)
def day_received(website, day, pv, feed):
    assert received(website, "days")[day] == {"date": day, "pv_kwh": pv, "feed_in_kwh": feed}


@then(parsers.parse('the import will fail naming "{name}"'))
def failed_naming(run, name):
    assert run["code"] == 1
    assert name in run["err"]


@then("the website will receive nothing")
def nothing_received(website):
    assert website.requests == []


@then("the payloads will be written to disk")
def written(run, tmp_path):
    assert run["code"] == 0, run["err"]
    [path] = (tmp_path / "payloads").iterdir()
    payload = json.loads(path.read_text())
    Draft202012Validator(SCHEMA).validate(payload)
    assert len(payload["buckets"]) == 2


@then(parsers.parse("the summary will report {days:d} power days and {missing:d} missing"))
def day_counts(run, days, missing):
    assert f"power days: {days}\n" in run["out"]
    assert f"missing power days: {missing} " in run["out"]


@then("the import will fail after one request")
def failed_once(run, website):
    assert run["code"] == 1
    assert len(website.requests) == 1
    assert "2025-06-01" in run["err"]
