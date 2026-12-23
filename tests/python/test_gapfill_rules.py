import json
from pathlib import Path

import pytest

from tests.python.gapfill_dump import DAY, Dump, Log, at
from tests.python.test_gapfill import (  # noqa: F401 (fixtures)
    bucket,
    day_entry,
    report_line,
    run,
    utc,
    website,
    written,
)

ROOT = Path(__file__).parents[2]
NEGATIVE_HOUR = [("all_generators", 100), ("consumer", -50), ("external_generator_s0", 10)]
ZERO_COUNTERS = [
    ("grid_energy_consumption_total", ["grid_draw_kwh"]),
    ("external_energy_production_total", ["pv_kwh", "consumption_kwh"]),
]
DAY_LENGTHS = [
    ("2026-03-29", "2026-03-30T00:00:00+02:00", 23),
    (DAY, "2026-11-04T00:00:00+01:00", 24),
    ("2026-10-25", "2026-10-26T00:00:00+01:00", 25),
]


@pytest.fixture
def whole_day():
    dump = Dump()
    dump.hours()
    return dump


def test_sends_on_request(run, website, whole_day):  # noqa: F811
    run["fill"](whole_day, "--send")

    sent = [json.loads(request[3]) for request in website.requests]
    assert run["code"] == 0
    assert [list(payload) for payload in sent] == [["buckets"], ["days"]]


@pytest.mark.parametrize("day, to, hours", DAY_LENGTHS)
def test_takes_the_length_of_a_day_from_berlin(run, day, to, hours):  # noqa: F811
    dump = Dump()
    dump.hours(day)

    run["fill"](dump, first=day, to=to)

    assert f"hourly, {hours} of {hours} hours" in report_line(run, day)
    assert len(written(run, "buckets")) == hours * 12
    assert day_entry(run, day)["grid_draw_kwh"] == 0


def test_tolerates_the_jitter_of_a_counter(run, whole_day):  # noqa: F811
    whole_day.counter("external_energy_production_total", "03:00", 979)
    whole_day.counter("external_energy_production_total", "12:00", 3000)

    run["fill"](whole_day)

    assert day_entry(run)["pv_kwh"] == 2
    assert day_entry(run)["consumption_kwh"] == 2


def test_omits_the_field_without_a_counter_at_the_day_edge(run, whole_day):  # noqa: F811
    rows = whole_day.data["hour"]["sensor.rct_power_storage_grid_energy_consumption_total"]
    del rows[0]

    run["fill"](whole_day)

    assert "grid_draw_kwh" not in day_entry(run)
    assert "no daily grid_draw_kwh (no counter at the day's start or end)" in report_line(run)


def test_keeps_the_intervals_of_a_day_without_any_counter(run, whole_day):  # noqa: F811
    for sensor in [name for name in whole_day.data["hour"] if name.endswith("_total")]:
        del whole_day.data["hour"][sensor]

    run["fill"](whole_day)

    assert len(written(run, "buckets")) == 24 * 12
    assert written(run, "days") == []
    assert "feed_in_kwh, grid_draw_kwh unreliable (hourly means)" in report_line(run)


def test_names_days_without_data(run, whole_day):  # noqa: F811
    run["fill"](whole_day, to="2026-11-05T00:00:00+01:00")

    assert "days with no data: 1 2026-11-04" in run["out"]


def test_leaves_out_an_unknown_sum_and_negative_consumption(run):  # noqa: F811
    dump = Dump()
    for sensor, value in NEGATIVE_HOUR:
        dump.mean(f"{sensor}_power", "10:00", value)
    dump.mean("grid_power", "11:00", 5)

    run["fill"](dump)

    entries = written(run, "buckets")
    assert entries[0] == {"time": utc("10:00"), "pv": 110}
    assert entries[12] == {"time": utc("11:00"), "grid": 5}
    assert "negative consumption left out of 12 intervals" in report_line(run)


def test_reports_mixed_resolution(run, whole_day):  # noqa: F811
    whole_day.fine_mean("grid_power", "10:00", 1)

    run["fill"](whole_day)

    assert "mixed, 24 of 24 hours" in report_line(run)


@pytest.mark.parametrize("to", ["2026-11-04T00:00:00", "2026-11-03T14:02:00+01:00"])
def test_needs_an_interval_start_as_the_end(run, whole_day, to):  # noqa: F811
    with pytest.raises(SystemExit):
        run["fill"](whole_day, to=to)


def test_rejects_an_empty_range(run, whole_day):  # noqa: F811
    run["fill"](whole_day, to=at("00:00").isoformat())

    assert run["code"] == 1
    assert "--to" in run["err"]


def test_rejects_another_file(run, tmp_path):  # noqa: F811
    class Other:
        def save(self, folder):
            (folder / "other.json").write_text("[]")
            return folder / "other.json"

    run["fill"](Other())

    assert run["code"] == 1
    assert "not a statistics dump" in run["err"]


def test_refuses_to_write_into_the_repository(run, whole_day):  # noqa: F811
    run["output"] = ROOT / "payloads"

    run["fill"](whole_day)

    assert run["code"] == 1
    assert not run["output"].exists()


def state_of(dump, sensor):
    return dump.data["hour"][f"sensor.rct_power_storage_{sensor}"]


@pytest.mark.parametrize("sensor, fields", ZERO_COUNTERS)
def test_omits_a_field_whose_counter_read_0_at_the_start(run, whole_day, sensor, fields):  # noqa: F811
    state_of(whole_day, sensor)[0]["state"] = 0

    run["fill"](whole_day)

    assert not set(fields) & set(day_entry(run))
    assert f"no daily {fields[0]} (counter read 0)" in report_line(run)


def test_counts_a_counter_that_stays_0(run, whole_day):  # noqa: F811
    for row in state_of(whole_day, "external_energy_production_total"):
        row["state"] = 0

    run["fill"](whole_day)

    assert day_entry(run)["pv_kwh"] == 0


def renamed(dump, prefix):
    """The hourly rows under other entity names."""
    other = Dump()
    for name, rows in dump.data["hour"].items():
        other.data["hour"][name.replace("sensor.rct_power_storage_", prefix)] = rows
    return other


@pytest.mark.parametrize("wrong_names", [False, True])
def test_keeps_earlier_payloads_if_there_is_nothing_to_write(run, whole_day, wrong_names):  # noqa: F811
    run["fill"](whole_day)
    earlier = sorted(run["output"].iterdir())

    run["fill"](renamed(whole_day, "sensor.other_") if wrong_names else Dump())

    assert run["code"] == 1
    assert "nothing to recover" in run["err"]
    assert sorted(run["output"].iterdir()) == earlier


def test_rejects_a_row_without_a_whole_start(run, whole_day):  # noqa: F811
    state_of(whole_day, "grid_power")[0]["start"] += 0.5

    run["fill"](whole_day)

    assert run["code"] == 1
    assert "not a statistics dump" in run["err"]


LOGGED = {"ea": 10, "eb": 20, "eac": 25, "eext": 5, "eload": 40, "ebat": -15, "soc": 0.5}
# Without the grid series.
MAPPED = {"pv": 35, "ac": 25, "consumption": 45, "battery": -15, "battery_soc": 50}


def test_maps_every_log_series(run):  # noqa: F811
    log = Log()
    for series, value in LOGGED.items():
        log.interval(series, "10:00", value)

    run["fill"](Dump(), log=log)

    assert written(run, "buckets") == [{"time": utc("10:00"), **MAPPED}]
    assert "log, 0 of 24 hours" in report_line(run)


def test_leaves_out_a_logged_sum_with_a_part_missing(run):  # noqa: F811
    log = Log()
    log.interval("ea", "10:00", 10)
    log.interval("eext", "10:00", 5)
    log.interval("eac", "10:00", 25)

    run["fill"](Dump(), log=log)

    assert written(run, "buckets") == [{"time": utc("10:00"), "ac": 25}]


def test_ignores_the_log_in_summer_time(run, whole_day):  # noqa: F811
    day = "2026-10-20"
    dump = Dump()
    dump.hours(day)
    log = Log(day)
    log.interval("eac", "10:00", 700)

    run["fill"](dump, first=day, to="2026-10-21T00:00:00+02:00", log=log)

    assert {entry["ac"] for entry in written(run, "buckets")} == {0}


def test_rejects_another_file_as_log(run, whole_day, tmp_path):  # noqa: F811
    class Other:
        def save(self, folder):
            (folder / "other.jsonl").write_text("[]\n")
            return folder / "other.jsonl"

    run["fill"](whole_day, log=Other())

    assert run["code"] == 1
    assert "not an inverter log" in run["err"]


def test_keeps_the_hourly_consumption_over_a_negative_logged_one(run):  # noqa: F811
    dump = Dump()
    dump.mean("consumer_power", "10:00", 500)
    dump.mean("external_generator_s0_power", "10:00", 0)
    log = Log()
    log.interval("eload", "10:00", -50)
    log.interval("eext", "10:00", 0)

    run["fill"](dump, log=log)

    assert bucket(run, "10:00")["consumption"] == 500
