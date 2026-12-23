import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from pytest_bdd import given, parsers, scenarios, then, when

from tests.python.fake_home import OK, Fake
from tests.python.gapfill_dump import DAY, Dump, Log, at
from tools.gapfill.main import main

scenarios("../../features/gapfill.feature")

ROOT = Path(__file__).parents[2]
SCHEMA = json.loads((ROOT / "contract/ingest.schema.json").read_text())
END = "2026-11-04T00:00:00+01:00"


@pytest.fixture
def dump():
    return Dump()


@pytest.fixture
def log():
    return Log()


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
        if "log" in span:
            arguments += ["--log", span["log"].save(tmp_path)]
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
def filled(dump, log, run):
    run["fill"](dump, **({"log": log} if log.entries else {}))
    assert run["code"] == 0, run["err"]


@when("the gap is filled up to that time")
def filled_up_to(dump, run, started):
    run["fill"](dump, to=started)
    assert run["code"] == 0, run["err"]


@when("the gap is filled without the send option")
def filled_only(dump, log, run):
    filled(dump, log, run)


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


@given(
    "the inverter had logged 5-minute values for an hour Home Assistant had kept only hourly",
)
def logged_hour(dump, log):
    dump.mean("grid_power", "10:00", 100)
    log.hour("egrid_load", "10:00", 700)
    log.hour("egrid_feed", "10:00", 0)


@given("a log entry had been stamped 12:00 by the inverter")
def stamped(log):
    noon = int(datetime.fromisoformat(f"{DAY}T12:00+00:00").timestamp())
    for stamp in range(noon - 600, noon + 900, 300):
        log.stamp("eac", stamp, 1000 if stamp == noon else 0)


@given("Home Assistant had held a 5-minute mean for a logged interval")
def fine_and_logged(dump, log):
    dump.fine_mean("inverter_ac_power", "10:00", 300)
    log.interval("eac", "10:00", 700)


@given("the log had had no entry for part of an interval")
def partly_logged(dump, log):
    dump.mean("inverter_ac_power", "10:00", 100)
    log.stamp("eac", int(at("10:00").timestamp()) + 7500, 700)


@given("both strings and the external generator had produced power")
def generators(log):
    for series, watts in (("ea", 1000), ("eb", 500), ("eext", -300)):
        log.interval(series, "10:00", watts)


@given("the house had drawn and fed in within one interval")
def drawn_and_fed(log):
    log.interval("egrid_load", "10:00", 200)
    log.interval("egrid_feed", "10:00", -900)


@given("the log had covered a day")
def logged_day(dump, log):
    dump.hours()
    dump.counter("grid_energy_consumption_total", "12:00", 4000)
    for hour in range(24):
        log.hour("egrid_load", f"{hour:02}:00", 1000)
        log.hour("egrid_feed", f"{hour:02}:00", 0)


@then("each interval will carry the logged value")
def logged_values(run):
    assert [entry["grid"] for entry in written(run, "buckets")] == [700] * 12


@then("its value will count for 09:53 to 09:58 UTC")
def shifted(run):
    found = {entry["time"][11:16]: entry["ac"] for entry in written(run, "buckets")}
    # 2 of its 5 minutes fall into the interval from 09:50, 3 into the one from 09:55.
    assert found == {"09:45": 0, "09:50": 400, "09:55": 600, "10:00": 0}


@then("that interval will keep the Home Assistant value")
def keeps_fine(run):
    assert bucket(run, "10:00")["ac"] == 300


@then("that interval will keep the hourly mean")
def keeps_hourly(run):
    assert bucket(run, "10:00")["ac"] == 100


@then("pv will be their sum")
def pv_sum(run):
    assert bucket(run, "10:00")["pv"] == 1800


@then("grid will be the net of both")
def net(run):
    assert bucket(run, "10:00")["grid"] == -700


@then("that day's energy will still come from the Home Assistant counters")
def counted(run):
    assert day_entry(run)["grid_draw_kwh"] == 3
