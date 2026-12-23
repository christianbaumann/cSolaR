import json
from datetime import UTC
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from pytest_bdd import given, parsers, scenarios, then, when

from tests.python.fake_home import OK, Fake
from tests.python.gapfill_dump import DAY, Dump, at
from tools.gapfill.main import main

scenarios("../../features/gapfill.feature")

ROOT = Path(__file__).parents[2]
SCHEMA = json.loads((ROOT / "contract/ingest.schema.json").read_text())
END = "2026-11-04T00:00:00+01:00"


@pytest.fixture
def dump():
    return Dump()


@pytest.fixture
def website():
    fake = Fake(OK)
    yield fake
    fake.stop()


@pytest.fixture
def run(tmp_path, website, capsys):
    """Fills the gap; exit code, output and errors."""
    config = tmp_path / "config.toml"
    config.write_text(f'[website]\nurl = "{website.url}"\ntoken = "secret-token"\n')
    result = {"output": tmp_path / "payloads"}

    def fill(dump, *extra, **span):
        arguments = [dump.save(tmp_path), "--from", span.get("first", DAY)]
        arguments += ["--to", span.get("to", END)]
        arguments += ["--output", result["output"], "--config", config, *extra]
        result["code"] = main([str(argument) for argument in arguments])
        result["out"], result["err"] = capsys.readouterr()

    result["fill"] = fill
    return result


def written(run, part):
    entries = []
    for path in sorted(run["output"].glob(f"*-{part}.json")):
        payload = json.loads(path.read_text())
        Draft202012Validator(SCHEMA).validate(payload)
        entries += payload[part]
    return entries


def utc(clock, day=DAY):
    return at(clock, day).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def bucket(run, clock):
    return next(entry for entry in written(run, "buckets") if entry["time"] == utc(clock))


def day_entry(run, day=DAY):
    return next((entry for entry in written(run, "days") if entry["date"] == day), {})


def report_line(run, day=DAY):
    return next(line for line in run["out"].splitlines() if line.startswith(f"{day}:"))


@given(
    parsers.parse(
        "Home Assistant had recorded an hourly grid mean of {watts:d} W from {clock}",
    )
)
def hourly_grid(dump, watts, clock):
    dump.mean("grid_power", clock, watts)


@given(parsers.parse("it had recorded a 5-minute grid mean of {watts:d} W at {clock}"))
def fine_grid(dump, watts, clock):
    dump.fine_mean("grid_power", clock, watts)


@given(parsers.parse("at {clock} the inverter had held PV {pv:d} W and consumer {watts:d} W"))
def house(dump, clock, pv, watts):
    dump.mean("all_generators_power", clock, pv)
    dump.mean("consumer_power", clock, watts)


@given(parsers.parse("at {clock} the external generator had held {watts:d} W"))
def external(dump, clock, watts):
    dump.mean("external_generator_s0_power", clock, watts)


@given(
    parsers.parse(
        "the PV total had risen by {kwh:d} kWh on a day whose day counter had carried over"
    )
)
def pv_total(dump, kwh):
    dump.hours()
    dump.counter("all_generators_energy_production_total", "12:00", 1000 + kwh * 1000)
    dump.row("generator_a_energy_production_day", at("00:00"), {"state": 30000})


@given(parsers.parse("Home Assistant had recorded every hour of a day but the one from {clock}"))
def hole(dump, clock):
    dump.hours(skip=(int(clock[:2]),))


@given("the grid draw total had dropped during a day")
def fallen(dump):
    dump.hours()
    dump.counter("grid_energy_consumption_total", "12:00", 200)
    dump.counter("grid_energy_consumption_total", "18:00", 1500)


@given("the total counters had been unreadable at a day's first midnight")
def unreadable(dump):
    dump.hours()
    for name, rows in dump.data["hour"].items():
        if name.endswith("_total"):
            del rows[0]


@given(parsers.parse("the collector had started at {clock}"), target_fixture="started")
def collector_started(dump, clock):
    dump.hours()
    return at(clock).isoformat()


@when("the gap is filled")
def filled(dump, run):
    run["fill"](dump)
    assert run["code"] == 0, run["err"]


@when("the gap is filled up to that time")
def filled_up_to(dump, run, started):
    run["fill"](dump, to=started)
    assert run["code"] == 0, run["err"]


@when("the gap is filled without the send option")
def filled_only(dump, run):
    filled(dump, run)


@then(parsers.parse("the intervals {first} to {last} will carry grid {watts:d}"))
def whole_hour(run, first, last, watts):
    entries = written(run, "buckets")
    assert [entry["grid"] for entry in entries] == [watts] * 12
    assert (entries[0]["time"], entries[-1]["time"]) == (utc(first), utc(last))


@then(parsers.parse("the interval {clock} will carry {field} {value:d}"))
def interval_value(run, clock, field, value):
    assert bucket(run, clock)[field] == value


@then(parsers.parse("that day will carry {field} {value:d}"))
def day_value(run, field, value):
    assert day_entry(run)[field] == value


@then(parsers.parse("no interval from {first} to {last} will be in the payloads"))
def no_intervals(run, first, last):
    times = [entry["time"] for entry in written(run, "buckets")]
    assert len(times) == 23 * 12
    assert not [time for time in times if utc(first) <= time <= utc(last)]


@then(parsers.parse("the report will name that day with {hours:d} of {total:d} hours"))
def hours_reported(run, hours, total):
    assert f"hourly, {hours} of {total} hours" in report_line(run)


@then(parsers.parse("that day will carry no {field}"))
def no_day_value(run, field):
    assert field not in day_entry(run)
    assert day_entry(run)["pv_kwh"] == 0


@then(parsers.parse("the report will name {field} of that day"))
def field_reported(run, field):
    line = report_line(run)
    assert f"no daily {field} (counter fell)" in line
    assert f"{field} derived from hourly means, unreliable" in line


@then(parsers.parse("the last interval will be {clock}"))
def last_interval(run, clock):
    assert written(run, "buckets")[-1]["time"] == utc(clock)


@then("that date will carry no daily energy")
def no_daily(run):
    assert day_entry(run) == {}
    assert "day not over" in report_line(run)


@then("that day's intervals will still be sent")
def still_sent(run):
    assert len(written(run, "buckets")) == 24 * 12
    assert day_entry(run) == {}


@then("the report will name the day as without daily energy")
def without_energy(run):
    assert "no daily energy, kWh derived from the intervals" in report_line(run)


@then("the payloads will be on disk")
def on_disk(run):
    assert written(run, "buckets")


@then("the website will have received nothing")
def nothing_received(website):
    assert website.requests == []
