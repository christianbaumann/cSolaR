"""Rules of the 5-minute history that the scenarios do not spell out."""

import logging
from datetime import timedelta
from urllib.parse import unquote

import pytest

from tests.python.history_home import DAY_SENSORS, local, stamp, utc

INTERVAL = {
    "pv": 4000,
    "ac": 3850,
    "consumption": 650,
    "grid": -1200,
    "battery": -600,
    "battery_soc": 72.5,
}


DAY = {"pv_kwh": 14.5, "feed_in_kwh": 5.5, "consumption_kwh": 7.25, "grid_draw_kwh": 1.5}


def test_an_interval_holds_only_the_measured_values_with_their_signs(history):
    history.home.report("battery_power", "-600")
    history.read_at(utc("10:01"))
    history.read_at(utc("10:05"))

    assert history.bucket("10:00") == {"time": "2026-06-01T10:00:00Z", **INTERVAL}


def test_an_interval_includes_the_external_generator_in_consumption(history):
    history.home.report("external_generator_s0_power", "-200")
    history.read_at(utc("10:01"))
    history.read_at(utc("10:05"))

    assert history.bucket("10:00")["consumption"] == 850


def test_the_running_interval_and_the_running_day_are_not_sent(history):
    history.read_at(utc("10:01"))
    history.read_at(utc("10:04"))

    assert history.rows("buckets") == history.rows("days") == []


def test_a_delivered_interval_is_not_sent_again(history):
    for clock in ("10:01", "10:05", "10:06", "10:07"):
        history.read_at(utc(clock))

    assert len(history.rows("buckets")) == 1


def test_a_long_backlog_is_sent_in_limited_batches(history):
    history.home.website.down = True
    history.read_every_5_minutes(utc("00:00"), utc("00:00", "2026-06-02") + timedelta(hours=1))
    history.home.website.down = False
    history.read_at(utc("01:01", "2026-06-02"))
    history.read_at(utc("01:02", "2026-06-02"))

    batches = [len(body["buckets"]) for body in history.home.website.accepted if "buckets" in body]
    assert batches == [288, 12]


def test_an_oversized_batch_is_split(history):
    history.home.website.down = True
    history.read_every_5_minutes(utc("10:00"), utc("10:20"))
    history.home.website.down = False

    def judge(path, body):
        return (413, {"error": "payload too large"}) if body.count(b'"time"') > 1 else None

    history.home.website.judge = judge
    history.read_at(utc("10:21"))

    assert len(history.rows("buckets")) == 4


def test_the_backlog_waits_when_the_website_cannot_be_reached(history):
    history.read_at(utc("10:01"))
    history.home.website.down = True
    history.home.website.requests.clear()
    history.read_at(utc("10:06"))

    assert len(history.home.website.requests) == 1


def test_a_broken_buffer_does_not_stop_live_values(history, caplog):
    (history.directory / "buffer.sqlite3").write_text("not a database")
    history.read_at(utc("10:01"))
    history.read_at(utc("10:02"))

    assert [set(body) for body in history.home.website.accepted] == [{"live"}, {"live"}]
    assert caplog.text.count("buffer: DatabaseError") == 1


def test_the_state_directory_of_the_service_holds_the_buffer(history, tmp_path, monkeypatch):
    state = tmp_path / "state"
    state.mkdir()
    monkeypatch.setenv("STATE_DIRECTORY", str(state))
    history.read_at(utc("10:01"))

    assert (state / "buffer.sqlite3").exists()


def test_a_day_holds_the_four_counters_with_feed_in_as_positive(history):
    history.read_at(local("23:55"))
    history.read_at(local("00:11", "2026-06-02"))

    assert history.rows("days") == [{"date": "2026-06-01", **DAY}]


def test_solar_needs_both_generators(history):
    history.home.history({})
    history.home.report(DAY_SENSORS[1], "unavailable")
    history.read_at(local("23:55"))
    history.read_at(local("00:11", "2026-06-02"))

    [day] = history.rows("days")
    assert "pv_kwh" not in day


@pytest.mark.parametrize("raw", ["2000", "-2000"])
def test_a_day_includes_the_external_generator(history, raw):
    history.home.report(DAY_SENSORS[5], raw)
    history.read_at(local("23:55"))
    history.read_at(local("00:11", "2026-06-02"))

    expected = {**DAY, "pv_kwh": 16.5, "consumption_kwh": 9.25}
    assert history.rows("days") == [{"date": "2026-06-01", **expected}]


def test_solar_needs_the_external_generator(history):
    history.home.history({})
    history.home.report(DAY_SENSORS[5], "unavailable")
    history.read_at(local("23:55"))
    history.read_at(local("00:11", "2026-06-02"))

    [day] = history.rows("days")
    assert "pv_kwh" not in day


def test_consumption_needs_the_external_generator(history):
    history.home.history({})
    history.home.report(DAY_SENSORS[5], "unavailable")
    history.read_at(local("23:55"))
    history.read_at(local("00:11", "2026-06-02"))

    [day] = history.rows("days")
    assert "consumption_kwh" not in day


def test_a_missed_day_consumption_includes_the_external_generator(history):
    history.home.history({DAY_SENSORS[3]: [9.5], DAY_SENSORS[5]: [-2000]})
    history.read_at(local("14:00"))
    history.read_at(local("08:00", "2026-06-02"))

    assert history.rows("days") == [{"date": "2026-06-01", "consumption_kwh": 11.5}]


def test_a_missed_day_without_external_history_has_no_consumption(history):
    history.home.history({DAY_SENSORS[3]: [9.5], DAY_SENSORS[4]: [1.5]})
    history.read_at(local("14:00"))
    history.read_at(local("08:00", "2026-06-02"))

    assert history.rows("days") == [{"date": "2026-06-01", "grid_draw_kwh": 1.5}]


def test_a_missed_day_includes_the_external_generator_from_the_history(history):
    states = {DAY_SENSORS[0]: [8.5], DAY_SENSORS[1]: [6], DAY_SENSORS[5]: [2000]}
    history.home.history(states)
    history.read_at(local("14:00"))
    history.read_at(local("08:00", "2026-06-02"))

    assert history.rows("days") == [{"date": "2026-06-01", "pv_kwh": 16.5}]


def test_a_finished_day_is_sent_once_and_not_before_00_10(history):
    history.read_at(local("23:55"))
    history.read_at(local("00:09", "2026-06-02"))
    assert history.rows("days") == []

    history.read_at(local("00:10", "2026-06-02"))
    history.read_at(local("00:11", "2026-06-02"))
    assert len(history.rows("days")) == 1


def test_counters_shortly_after_midnight_are_ignored(history):
    """A slow poll can still show yesterday's counters for the new day."""
    history.home.history(500)
    history.read_at(local("00:05", "2026-06-02"))
    history.read_at(local("00:11", "2026-06-03"))

    assert history.rows("days") == []


def test_counters_before_23_50_do_not_finish_a_day(history):
    history.home.history({DAY_SENSORS[3]: [9.5], DAY_SENSORS[5]: [0]})
    history.read_at(local("23:45"))
    history.read_at(local("00:11", "2026-06-02"))

    assert history.rows("days") == [{"date": "2026-06-01", **DAY, "consumption_kwh": 9.5}]


def test_the_history_is_asked_for_that_local_date(history):
    history.home.history({})
    history.read_at(local("14:00"))
    history.read_at(local("08:00", "2026-06-02"))

    paths = [unquote(request[1]) for request in history.home.ha.requests]
    [path] = [path for path in paths if path.startswith("/api/history/")]
    assert path.startswith("/api/history/period/2026-05-31T22:10:00+00:00?")
    assert "end_time=2026-06-01T22:00:00+00:00" in path
    assert all(sensor in path for sensor in DAY_SENSORS)


def test_every_day_of_a_longer_stop_is_fetched(history):
    history.home.history({DAY_SENSORS[3]: [9.5], DAY_SENSORS[5]: [0]})
    history.read_at(local("14:00"))
    history.restart()
    history.read_at(local("08:00", "2026-06-04"))

    dates = [day["date"] for day in history.rows("days")]
    assert dates == ["2026-06-01", "2026-06-02", "2026-06-03"]


def test_days_older_than_the_recorder_keeps_are_given_up(history, caplog):
    caplog.set_level(logging.INFO)
    history.home.history({DAY_SENSORS[3]: [9.5], DAY_SENSORS[5]: [0]})
    history.read_at(local("14:00"))
    history.restart()
    history.read_at(local("08:00", "2026-06-21"))

    dates = [day["date"] for day in history.rows("days")]
    assert dates == [f"2026-06-{day}" for day in range(11, 21)]
    assert "no day values for 2026-06-01" in caplog.text
    assert "no day values for 2026-06-02 to 2026-06-10" in caplog.text


def test_a_history_reply_without_usable_values_is_retried(history):
    history.home.history({DAY_SENSORS[3]: ["unknown"]})
    history.read_at(local("14:00"))
    history.read_at(local("08:00", "2026-06-02"))
    assert history.rows("days") == []

    history.home.history({DAY_SENSORS[3]: [9.5], DAY_SENSORS[5]: [0]})
    history.read_at(local("08:01", "2026-06-02"))
    assert history.rows("days") == [{"date": "2026-06-01", "consumption_kwh": 9.5}]


def test_interval_times_are_utc(history):
    history.read_at(local("10:01"))
    history.read_at(local("10:05"))

    assert history.rows("buckets")[0]["time"] == stamp(local("10:00"))


def test_a_counter_reset_before_midnight_does_not_erase_the_day(history):
    """The inverter's clock may run ahead of the Pi's."""
    history.read_at(local("23:55"))
    history.solar_counters(0, 0)
    history.read_at(local("23:59"))
    history.read_at(local("00:11", "2026-06-02"))

    assert history.rows("days")[0]["pv_kwh"] == DAY["pv_kwh"]


def test_a_missing_counter_is_taken_from_the_history(history):
    states = {DAY_SENSORS[0]: [8.5], DAY_SENSORS[1]: [6], DAY_SENSORS[5]: [0]}
    history.home.history(states)
    history.home.report(DAY_SENSORS[1], "unavailable")
    history.read_at(local("23:55"))
    history.read_at(local("00:11", "2026-06-02"))

    assert history.rows("days") == [{"date": "2026-06-01", **DAY}]


def test_a_failing_history_does_not_hold_back_a_finished_day(history):
    history.home.history(500)
    history.read_at(local("14:00"))
    history.read_at(local("23:55", "2026-06-02"))
    history.read_at(local("00:11", "2026-06-03"))

    assert [day["date"] for day in history.rows("days")] == ["2026-06-02"]


def test_the_history_is_not_asked_while_home_assistant_is_unreachable(history):
    history.read_at(local("14:00"))
    history.home.ha.down = True
    history.home.ha.requests.clear()
    history.read_at(local("08:00", "2026-06-02"))

    assert [request[1] for request in history.home.ha.requests] == ["/api/states"]


def test_a_website_refusing_everything_does_not_stall_the_readings(history):
    history.home.website.down = True
    history.read_every_5_minutes(utc("00:00"), utc("12:00"))
    history.home.website.down = False
    history.home.website.status = 400
    history.home.website.requests.clear()
    history.read_at(utc("12:01"))

    assert len(history.home.website.requests) <= 25


def test_a_day_home_assistant_did_not_record_is_not_taken_from_an_older_state(history):
    history.home.history({}, before=dict.fromkeys(DAY_SENSORS, 8.5))
    history.read_at(local("14:00"))
    history.read_at(local("09:00", "2026-06-04"))

    assert history.rows("days") == []


def test_a_counter_that_never_changed_counts_if_others_did(history):
    history.home.history({DAY_SENSORS[3]: [9.5]}, before={DAY_SENSORS[4]: 0, DAY_SENSORS[5]: 0})
    history.read_at(local("14:00"))
    history.read_at(local("08:00", "2026-06-02"))

    assert history.rows("days") == [
        {"date": "2026-06-01", "consumption_kwh": 9.5, "grid_draw_kwh": 0}
    ]


def test_an_older_state_does_not_outweigh_what_was_recorded_that_day(history):
    history.home.history(
        {DAY_SENSORS[3]: [("22:00", 2)]}, before={DAY_SENSORS[3]: 30, DAY_SENSORS[5]: 0}
    )
    history.read_at(local("14:00"))
    history.read_at(local("08:00", "2026-06-02"))

    assert history.rows("days") == [{"date": "2026-06-01", "consumption_kwh": 2}]


def test_an_inverter_clock_far_ahead_does_not_book_the_day_as_zero(history):
    history.read_at(local("22:00"))
    history.solar_counters(0, 0)
    for sensor in DAY_SENSORS[2:]:
        history.home.report(sensor, "0")
    history.read_at(local("23:00"))
    history.read_at(local("23:55"))
    history.read_at(local("00:11", "2026-06-02"))

    assert history.rows("days") == [{"date": "2026-06-01", **DAY}]


def test_a_counter_reset_in_the_history_does_not_erase_the_day(history):
    history.home.history({DAY_SENSORS[3]: [7, ("22:00", 9.5), ("23:00", 0)], DAY_SENSORS[5]: [0]})
    history.read_at(local("14:00"))
    history.read_at(local("08:00", "2026-06-02"))

    assert history.rows("days") == [{"date": "2026-06-01", "consumption_kwh": 9.5}]


def test_evening_counters_alone_do_not_finish_a_day(history):
    history.home.history(500)
    history.read_at(local("22:00"))
    history.read_at(local("08:00", "2026-06-02"))

    assert history.rows("days") == []


def test_a_counter_not_read_late_is_taken_from_the_history(history):
    history.home.history({DAY_SENSORS[3]: [9.9], DAY_SENSORS[5]: [0]})
    history.read_at(local("21:00"))
    history.home.report(DAY_SENSORS[3], "unavailable")
    history.read_at(local("23:55"))
    history.read_at(local("00:11", "2026-06-02"))

    assert history.rows("days") == [{"date": "2026-06-01", **DAY, "consumption_kwh": 9.9}]


def test_an_older_state_is_dropped_if_the_sensor_only_became_unavailable(history):
    states = {DAY_SENSORS[3]: [3], DAY_SENSORS[2]: ["unavailable"], DAY_SENSORS[5]: [0]}
    history.home.history(states, before={DAY_SENSORS[2]: -5.5})
    history.read_at(local("14:00"))
    history.read_at(local("08:00", "2026-06-02"))

    assert history.rows("days") == [{"date": "2026-06-01", "consumption_kwh": 3}]
