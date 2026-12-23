import json
import logging
import sqlite3

from pytest_bdd import given, parsers, scenarios, then, when

from tests.python.history_home import DAY_SENSORS, local, stamp, utc

scenarios("../../features/collector_history.feature")

LOCAL = "local time on {date}"


@given(parsers.parse("the inverter had reported {watts:d} W solar at {clock}"))
def solar_at(history, watts, clock):
    history.home.report("all_generators_power", str(watts))
    history.read_at(utc(clock))


@given(parsers.parse("the house had drawn {watts:d} W from the grid at {clock}"))
def grid_at(history, watts, clock):
    history.home.report("grid_power", str(watts))
    history.read_at(utc(clock))


@given(parsers.parse("Home Assistant had reported no value for grid power at {clock}"))
def no_grid_at(history, clock):
    history.home.report("grid_power", "unavailable")
    history.read_at(utc(clock))


@given(parsers.parse("Home Assistant had been unreachable from {start} to {end}"))
def home_assistant_down(history, start, end):
    history.home.ha.down = True
    history.read_every_5_minutes(utc(start), utc(end))
    history.home.ha.down = False


@given("the collector had been restarted")
def restarted(history):
    history.restart()


@given(parsers.parse("the website had been unreachable from {start} to {end}"))
def website_down(history, start, end):
    history.home.website.down = True
    history.read_every_5_minutes(utc(start), utc(end))
    history.home.website.down = False


@given(
    parsers.parse("the website had refused deliveries with HTTP {status:d} from {start} to {end}")
)
def website_refuses(history, status, start, end):
    history.home.website.status = status
    history.read_every_5_minutes(utc(start), utc(end))
    history.home.website.status = 200


@given(parsers.parse("the website had considered the interval at {clock} invalid"))
def invalid_interval(history, clock, caplog):
    caplog.set_level(logging.INFO)
    bad = stamp(utc(clock))

    def judge(path, body):
        rows = json.loads(body).get("buckets", [])
        return (400, {"error": "invalid"}) if any(row["time"] == bad for row in rows) else None

    history.home.website.judge = judge


@given(
    parsers.parse(
        "the day counters had last shown {kwh:f} kWh solar at {clock} local time on {date}"
    )
)
def counters(history, kwh, clock, date):
    history.solar_counters(16, round(kwh - 16, 3))
    history.read_at(local(clock, date))
    history.solar_counters(0, 0)


@given(parsers.parse("the website had been unreachable since {clock} local time on {date}"))
def website_down_since(history, clock, date):
    history.home.website.down = True
    history.read_at(local(clock, date))


@given(parsers.parse("the collector had taken a reading at {clock} local time on {date}"))
def earlier_reading(history, clock, date):
    history.read_at(local(clock, date))


@given(parsers.parse("the collector had been stopped at {clock} local time on {date}"))
def stopped(history, clock, date):
    history.read_at(local(clock, date))
    history.restart()


@given(parsers.parse("Home Assistant had last recorded {kwh:f} kWh solar for {date}"))
def recorded(history, kwh, date):
    states = dict.fromkeys(DAY_SENSORS, [0])
    states[DAY_SENSORS[0]] = [3, 16, "unavailable"]
    states[DAY_SENSORS[1]] = [2, round(kwh - 16, 3)]
    history.home.history(states)


@given(
    parsers.parse("Home Assistant's history had been unreadable at {clock} local time on {date}"),
    target_fixture="readable",
)
def history_unreadable(history, clock, date):
    readable = history.home.ha.judge
    history.home.history(500)
    history.read_at(local(clock, date))
    assert history.rows("days") == []
    return readable


@when(parsers.parse("the interval ends at {clock}"))
def interval_ends(history, clock):
    history.read_at(utc(clock))


@when(parsers.re(r"the collector takes a reading at (?P<clock>[\d:]+)"))
def reading(history, clock):
    history.read_at(utc(clock))


@when(parsers.parse("the collector takes a reading at {clock} local time on {date}"))
def local_reading(history, clock, date):
    history.read_at(local(clock, date))


@when(parsers.parse("the website is reachable again at {clock} local time on {date}"))
def website_back(history, clock, date):
    history.home.website.down = False
    history.read_at(local(clock, date))


@when(parsers.parse("the history is readable again at {clock} local time on {date}"))
def history_back(history, readable, clock, date):
    history.home.ha.judge = readable
    history.read_at(local(clock, date))


@then(parsers.parse("the website will receive {watts:d} W solar for the interval at {clock}"))
def solar_average(history, watts, clock):
    assert history.bucket(clock)["pv"] == watts


@then(parsers.parse("the website will receive {watts:d} W grid for the interval at {clock}"))
def grid_average(history, watts, clock):
    assert history.bucket(clock)["grid"] == watts


@then("the website will receive no interval")
def no_interval(history):
    assert history.rows("buckets") == []


@then(parsers.parse("the website will receive all {count:d} intervals from {clock}, oldest first"))
def all_intervals(history, count, clock):
    start = utc(clock).timestamp()
    times = [row["time"] for row in history.rows("buckets")]

    assert times == [stamp(utc(clock).fromtimestamp(start + 300 * n, utc(clock).tzinfo))
                     for n in range(count)]  # fmt: skip


@then(parsers.parse("the website will receive the intervals at {first} and {second}"))
def two_intervals(history, first, second):
    times = [row["time"] for row in history.rows("buckets")]

    assert times == [stamp(utc(first)), stamp(utc(second))]


@then(parsers.parse("the interval at {clock} will stay on the Pi"))
def stays(history, clock):
    with sqlite3.connect(history.directory / "buffer.sqlite3") as buffer:
        kept = buffer.execute("SELECT key, refused FROM outbox").fetchall()

    assert kept == [(stamp(utc(clock)), 1)]


@then(parsers.parse("the log will name the refused interval at {clock}"))
def refusal_logged(caplog, clock):
    assert f"{stamp(utc(clock))} refused with HTTP 400" in caplog.text


@then(parsers.parse("the website will receive {kwh:f} kWh solar for {date}"))
def day_received(history, kwh, date):
    [day] = history.rows("days")

    assert (day["date"], day["pv_kwh"]) == (date, kwh)
