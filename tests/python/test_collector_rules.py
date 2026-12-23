"""Rules of the collector that the scenarios do not spell out."""

import logging
import signal
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import pytest

from collector.adapters.config import ConfigError
from collector.domain.schedule import run_every
from collector.main import build, guarded
from tests.python.fake_home import OK, PREFIX, Home

ROOT = Path(__file__).parents[2]
NOW = datetime(2026, 6, 1, 10, 0, 30, tzinfo=UTC)
EXPECTED_HOUSE = {
    "pv": 4000,
    "ac": 3850,
    "consumption": 650,
    "grid": -1200,
    "battery": -600,
    "battery_soc": 72.5,
    "status": {"faults": []},
    "totals": {
        "pv_kwh": 12345.6,
        "feed_in_kwh": 4567.8,
        "consumption_kwh": 9876.5,
        "grid_draw_kwh": 2345.6,
    },
}


@pytest.fixture
def home():
    home = Home()
    yield home
    home.stop()


@pytest.fixture
def read(home, tmp_path, caplog):
    """Takes readings with one collector and returns what arrived last."""
    caplog.set_level(logging.INFO)
    built = []

    def take(**settings):
        if not built:
            path = tmp_path / "config.toml"
            path.write_text(home.config(**settings))
            built.append(build(path, lambda: NOW))
        home.website.requests.clear()
        built[0].take_reading()
        received = home.received()
        return received[-1]["live"] if received else None

    return take


def test_fixtures_map_to_contract_units_and_only_total_generation(read):
    live = read()
    del live["time"], live["car"]

    assert live == EXPECTED_HOUSE


def test_sources_are_only_read_with_their_token(home, read):
    read()
    [(method, path, headers, _)] = home.ha.requests

    assert (method, path, headers["Authorization"]) == ("GET", "/api/states", "Bearer ha-secret")
    assert [request[:2] for request in home.evcc.requests] == [("GET", "/api/state")]
    assert home.website.requests[0][2]["X-Api-Token"] == "website-secret"


@pytest.mark.parametrize(
    "state", ["unavailable", "unknown", "", "n/a", "nan", "inf", "2000000", None]
)
def test_unreadable_value_is_omitted(home, read, state):
    home.report("grid_power", state)

    assert "grid" not in read()


@pytest.mark.parametrize("raw", ["1500", "-1500"])
def test_external_generator_counts_as_generation_whatever_its_sign(home, read, raw):
    home.report("external_generator_s0_power", raw)

    assert read()["pv"] == 5500


@pytest.mark.parametrize("raw", ["2500000", "-2500000"])
def test_lifetime_total_includes_the_external_generator(home, read, raw):
    home.report("external_energy_production_total", raw)

    assert read()["totals"]["pv_kwh"] == 14845.6


@pytest.mark.parametrize("sensor", ["all_generators_power", "external_generator_s0_power"])
def test_no_partial_solar_power_is_sent(home, read, sensor):
    home.report(sensor, "unavailable")

    assert "pv" not in read()


@pytest.mark.parametrize(
    "sensor",
    ["all_generators_energy_production_total", "external_energy_production_total"],
)
def test_no_partial_solar_total_is_sent(home, read, sensor):
    home.report(sensor, "unavailable")

    assert "pv_kwh" not in read()["totals"]


@pytest.mark.parametrize(("consumer", "raw"), [("650", "-1500"), ("-800", "1500")])
def test_consumption_adds_the_external_generators_magnitude(home, read, consumer, raw):
    """The inverter's own figure turns negative while the external generator feeds in."""
    home.report("consumer_power", consumer)
    home.report("external_generator_s0_power", raw)

    assert read()["consumption"] == float(consumer) + 1500


@pytest.mark.parametrize("raw", ["2500000", "-2500000"])
def test_lifetime_consumption_includes_the_external_generator(home, read, raw):
    home.report("external_energy_production_total", raw)

    assert read()["totals"]["consumption_kwh"] == 12376.5


@pytest.mark.parametrize("sensor", ["consumer_power", "external_generator_s0_power"])
def test_no_partial_consumption_power_is_sent(home, read, sensor):
    home.report(sensor, "unavailable")

    assert "consumption" not in read()


@pytest.mark.parametrize(
    "sensor",
    ["consumer_energy_consumption_total", "external_energy_production_total"],
)
def test_no_partial_consumption_total_is_sent(home, read, sensor):
    home.report(sensor, "unavailable")

    assert "consumption_kwh" not in read()["totals"]


@pytest.mark.parametrize("unit", ["VA", None])
def test_unknown_unit_is_omitted(home, read, unit):
    home.ha.body[0]["attributes"] = {"unit_of_measurement": unit}

    assert "pv" not in read()


def test_no_readable_house_value_sends_no_house_part(home, read):
    for state in home.ha.body:
        state["state"] = "unavailable"

    assert set(read()) == {"time", "car"}


@pytest.mark.parametrize("state", ["", "01", "no fault", "0000 ", "1" * 200])
def test_unexpected_fault_format_is_omitted_and_logged(home, read, caplog, state):
    home.report("faults", state)

    assert "status" not in read()
    assert "faults: unexpected format" in caplog.text


@pytest.mark.parametrize("length", [113, 114, 128])
def test_every_register_length_is_a_fault_within_the_contract_text(home, read, length):
    home.report("faults", "1" * length)
    [text] = read()["status"]["faults"]

    assert text == f"Störung (Code {'1' * length})"[:128]


def test_missing_entity_is_logged_once_by_name(home, read, caplog):
    del home.ha.body[0]

    assert "pv" not in read()
    read()

    assert caplog.text.count(f"{PREFIX}all_generators_power: not found") == 1


def test_entity_id_can_be_configured(home, read):
    home.ha.body[0]["entity_id"] = "sensor.roof"

    assert read(entities='all_generators_power = "sensor.roof"')["pv"] == 4000


@pytest.mark.parametrize("soc", [0, None, 101])
def test_implausible_charge_level_is_omitted(home, read, soc):
    home.loadpoint(vehicleSoc=soc)

    assert "soc" not in read()["car"]


def test_unplugged_car_keeps_measured_power_and_has_no_name(home, read):
    home.loadpoint(connected=False, charging=True, chargePower=3)

    assert read()["car"] == {"connected": False, "charging": False, "power": 3}


def test_absent_evcc_flags_mean_not_connected(home, read):
    home.leave_out("connected", "charging")

    assert read()["car"] == {"connected": False, "charging": False, "power": 1400}


def test_absent_charging_flag_means_not_charging(home, read):
    home.leave_out("charging")

    assert read()["car"]["charging"] is False


@pytest.mark.parametrize("flag", [None, 0, "false"])
def test_unreadable_evcc_flags_stay_unknown(home, read, flag):
    home.loadpoint(connected=flag, charging=flag)

    assert read()["car"] == {"power": 1400}


def test_configured_vehicle_name_wins(read):
    assert read(evcc='vehicle_name = "Family car"')["car"]["name"] == "Family car"


def test_empty_vehicle_title_sends_no_name(home, read):
    home.loadpoint(vehicleTitle="")

    assert "name" not in read()["car"]


def test_wrapped_evcc_state_is_accepted(home, read):
    home.evcc.body = {"result": home.evcc.body}

    assert read()["car"]["soc"] == 55


def test_loadpoint_is_picked_by_title(home, read):
    home.evcc.body["loadpoints"].insert(0, {"title": "Heater", "chargePower": 9})

    assert read(evcc='loadpoint = "Garage"')["car"]["power"] == 1400


@pytest.mark.parametrize("settings", ["", 'loadpoint = "Carport"'])
def test_unclear_loadpoint_sends_no_car(home, read, caplog, settings):
    home.evcc.body["loadpoints"].append({"title": "Heater"})

    assert "car" not in read(evcc=settings)
    assert "evcc: no matching loadpoint" in caplog.text


@pytest.mark.parametrize("body", [[], {"loadpoints": "none"}, {"loadpoints": [None]}])
def test_unexpected_evcc_answer_sends_no_car(home, read, body):
    home.evcc.body = body

    assert "car" not in read()


def test_redirect_is_not_followed(home, read, caplog):
    home.ha.status, home.ha.headers = 302, {"Location": f"{home.evcc.url}/elsewhere"}

    assert "pv" not in read()
    assert [request[1] for request in home.evcc.requests] == ["/api/state"]
    assert "Home Assistant: refused with HTTP 302" in caplog.text


@pytest.mark.parametrize("body", [{"status": "stored"}, "ok", []])
def test_delivery_counts_only_with_status_ok(home, read, caplog, body):
    home.website.body = body
    read()

    assert "website: unexpected reply" in caplog.text


def test_outage_is_logged_once_and_recovery_once(home, read, caplog):
    for down in (True, True, False, False):
        home.website.down = home.evcc.down = down
        read()

    for name in ("website", "evcc"):
        lines = [line for line in caplog.messages if line.startswith(f"{name}: ")]
        assert len(lines) == 2, lines
        assert lines[1] == f"{name}: working again"


def test_a_changed_reason_is_logged_again(home, read, caplog):
    home.website.down = True
    read()
    home.website.down, home.website.status = False, 401
    read()
    read()

    first, second = [line for line in caplog.messages if line.startswith("website: ")]
    assert "unreachable" in first
    assert second == "website: refused with HTTP 401"


def test_no_token_appears_in_any_log(home, read, caplog):
    caplog.set_level(logging.DEBUG)
    for status in (200, 401, 302):
        home.ha.status = home.website.status = status
        home.website.body = OK
        read()
    home.ha.down = home.website.down = True
    read()

    assert caplog.messages
    assert "secret" not in caplog.text


def rejected(tmp_path, text):
    path = tmp_path / "config.toml"
    path.write_text(text)
    with pytest.raises(ConfigError) as error:
        build(path, lambda: NOW)
    return str(error.value)


@pytest.mark.parametrize(
    "setting", ["website.url", "website.token", "home_assistant.token", "evcc.url"]
)
def test_missing_setting_fails_at_start(home, tmp_path, setting):
    section, key = setting.split(".")
    head, rest = home.config().split(f"[{section}]\n")
    rest = rest.replace(f"{key} =", f"unused_{key} =", 1)

    assert setting in rejected(tmp_path, f"{head}[{section}]\n{rest}")


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('"ha-secret"', '"ha\\nsecret"'),
        ('"ha-secret"', "ha-secret"),
        ("[evcc]", '[evcc]\ncharge_level = "no"'),
        ("[evcc]", f'[evcc]\nvehicle_name = "{"x" * 65}"'),
        ("[home_assistant.entities]", '[home_assistant.entities]\ngrid = "sensor.x"'),
        ('url = "http://', 'url = "file://'),
        ('url = "http://127.0.0.1', 'url = "http://[abc'),
        ('url = "http://127.0.0.1:', 'url = "http://127.0.0.1:x'),
    ],
)
def test_bad_setting_fails_without_showing_secrets(home, tmp_path, old, new):
    assert "secret" not in rejected(tmp_path, home.config().replace(old, new, 1))


def test_missing_settings_file_ends_the_program_with_a_message(tmp_path):
    command = [sys.executable, "-m", "collector.main", str(tmp_path / "none.toml")]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=20)

    assert result.returncode == 1
    assert "none.toml" in result.stderr
    assert "Traceback" not in result.stderr


def wait_for_delivery(home):
    deadline = time.monotonic() + 10
    while not home.website.requests and time.monotonic() < deadline:
        time.sleep(0.05)


def test_the_program_delivers_and_ends_quietly_on_ctrl_c(home, tmp_path):
    (tmp_path / "config.toml").write_text(home.config())
    command = [sys.executable, "-m", "collector.main", str(tmp_path / "config.toml")]
    with subprocess.Popen(command, cwd=ROOT, stderr=subprocess.PIPE, text=True) as process:
        wait_for_delivery(home)
        process.send_signal(signal.SIGINT)
        log = process.communicate(timeout=10)[1]

    assert (process.returncode, len(home.received()), log) == (0, 1, "")


def test_example_settings_are_complete():
    build(ROOT / "collector/config.example.toml", lambda: NOW)


class Stop(Exception):
    pass


class FakeTimer:
    """A clock that moves only when somebody sleeps or a run takes time."""

    def __init__(self, durations):
        self.now, self.starts, self.durations = 100.0, [], list(durations)

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds

    def job(self):
        if not self.durations:
            raise Stop
        self.starts.append(self.now)
        self.now += self.durations.pop(0)


def test_readings_keep_a_30_second_grid_and_skip_missed_slots():
    timer = FakeTimer([1, 5, 70, 2, 1])
    with pytest.raises(Stop):
        run_every(30, timer.job, timer)

    assert timer.starts == [100, 130, 160, 250, 280]


class LateTimer(FakeTimer):
    """Time passes between any two looks at the clock."""

    def monotonic(self):
        self.now += 20
        return self.now

    def sleep(self, seconds):
        assert seconds >= 0
        raise Stop


def test_a_slot_passing_during_the_wait_does_not_end_the_program():
    with pytest.raises(Stop):
        run_every(30, lambda: None, LateTimer([]))


def test_a_defect_in_one_reading_is_logged_without_its_values(caplog):
    def job():
        raise KeyError("household value")

    guarded(job)()

    assert caplog.messages == ["reading failed: KeyError"]
