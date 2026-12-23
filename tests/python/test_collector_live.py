import json
import logging
from datetime import UTC, datetime
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from pytest_bdd import given, parsers, scenarios, then, when

from collector.main import build
from tests.python.fake_home import Home

scenarios("../../features/collector_live.feature")

SCHEMA = json.loads((Path(__file__).parents[2] / "contract/ingest.schema.json").read_text())
NOW = datetime(2026, 6, 1, 10, 0, 30, tzinfo=UTC)
CAR = {"name": "Example EV", "connected": True, "charging": True, "power": 1400, "soc": 55}
HOUSE = {"pv", "ac", "consumption", "grid", "battery", "battery_soc", "totals", "status"}


@pytest.fixture
def home():
    home = Home()
    yield home
    home.stop()
    for payload in home.received():
        Draft202012Validator(SCHEMA).validate(payload)


@pytest.fixture
def settings():
    return {"evcc": ""}


@pytest.fixture
def collector(home, settings, tmp_path):
    """Built on first use, after the Given steps have changed the settings."""
    built = []

    def get():
        if not built:
            path = tmp_path / "config.toml"
            path.write_text(home.config(**settings))
            built.append(build(path, lambda: NOW))
        return built[0]

    return get


def live(home):
    [payload] = home.received()
    return payload["live"]


@given(
    parsers.parse("the inverter had reported {solar:d} W solar and {used:d} W house consumption")
)  # noqa: E501
def reported_solar(home, solar, used):
    home.report("all_generators_power", str(solar))
    home.report("consumer_power", str(used))


@given(
    parsers.parse(
        "the inverter had reported {strings:d} W from its strings"
        " and {external:d} W from the external generator"
    )
)
def reported_generators(home, strings, external):
    home.report("all_generators_power", str(strings))
    home.report("external_generator_s0_power", str(external))


@then(parsers.parse("the website will receive {solar:d} W solar"))
def solar_received(home, solar):
    assert live(home)["pv"] == solar


@given(
    parsers.parse(
        "the inverter had reported {used:d} W consumption"
        " and {external:d} W from the external generator"
    )
)
def reported_consumption(home, used, external):
    home.report("consumer_power", str(used))
    home.report("external_generator_s0_power", str(external))


@then(parsers.parse("the website will receive {used:d} W consumption"))
def consumption_received(home, used):
    assert live(home)["consumption"] == used


@given(parsers.parse("the car had been charging with {power:d} W at {soc:d} %"))
def car_charging(home, power, soc):
    home.loadpoint(connected=True, charging=True, chargePower=power, vehicleSoc=soc)


@given(parsers.parse("the house had been feeding {watts:d} W into the grid"))
def feeding(home, watts):
    home.report("grid_power", str(-watts))


@given(parsers.parse("the house had been drawing {watts:d} W from the grid"))
def drawing(home, watts):
    home.report("grid_power", str(watts))


@given(parsers.parse("the house had been charging the battery with {watts:d} W"))
def charging_battery(home, watts):
    home.report("battery_power", str(-watts))


@given(parsers.parse("the house had been discharging the battery with {watts:d} W"))
def discharging_battery(home, watts):
    home.report("battery_power", str(watts))


@given("the car had been unplugged")
def unplugged(home):
    home.loadpoint(connected=False, charging=False, chargePower=0, vehicleSoc=55)


@given("evcc had left the connected and charging flags of the unplugged car out of its reply")
def flags_left_out(home):
    home.loadpoint(chargePower=0)
    home.leave_out("connected", "charging")


@given("the charge level had been switched off in the settings")
def charge_level_off(settings):
    settings["evcc"] = "charge_level = false"


@given(parsers.parse("the car had been plugged in at {soc:d} %"))
def plugged_in(home, soc):
    home.loadpoint(connected=True, vehicleSoc=soc)


@given("evcc had been unreachable")
def evcc_down(home):
    home.evcc.down = True


@given("Home Assistant had been unreachable")
def home_assistant_down(home):
    home.ha.down = True


@given("Home Assistant had reported no value for grid power")
def no_grid(home):
    home.report("grid_power", "unavailable")


@given("Home Assistant had reported no value for faults")
def no_faults(home):
    home.report("faults", "unknown")


@given(parsers.parse('the inverter had reported the fault code "{bits}"'))
def fault(home, bits):
    home.report("faults", bits)


@given(
    parsers.parse("the website had been unreachable while the inverter reported {solar:d} W solar")
)
def missed_reading(home, collector, solar):
    home.report("all_generators_power", str(solar))
    home.website.down = True
    collector().take_reading()
    home.website.down = False
    home.website.requests.clear()


@given(parsers.parse("the inverter then reported {solar:d} W solar"))
def later_solar(home, solar):
    home.report("all_generators_power", str(solar))


@given("the website had refused the previous reading")
def refused(home, collector, caplog):
    caplog.set_level(logging.INFO)
    home.website.status, home.website.body = 401, {"error": "unauthorised"}
    collector().take_reading()
    home.website.status, home.website.body = 200, {"status": "ok"}
    home.website.requests.clear()


@when("the collector takes a reading")
def take_reading(collector):
    collector().take_reading()


@then("the website will receive these values as of that moment")
def all_values(home):
    values = live(home)
    house = (values["time"], values["pv"], values["consumption"])
    assert house == ("2026-06-01T10:00:30Z", 4000, 650)
    assert values["car"] == CAR


@then(parsers.parse("the website will receive {field:w} {value:d}"))
def one_value(home, field, value):
    assert live(home)[field] == value


@then("the website will receive the car as not connected and not charging")
def car_unplugged(home):
    car = live(home)["car"]
    assert (car["connected"], car["charging"]) == (False, False)


@then("the website will receive no charge level")
def no_charge_level(home):
    assert "soc" not in live(home)["car"]


@then("the website will receive the car values without a charge level")
def car_without_soc(home):
    car = live(home)["car"]
    assert car["connected"] is True
    assert "soc" not in car


@then("the website will receive the house values")
def house_values(home):
    assert set(live(home)) >= HOUSE


@then("the website will receive the car values")
def car_values(home):
    assert live(home)["car"]["power"] == 1400


@then("the website will receive no car values")
def no_car(home):
    assert "car" not in live(home)


@then("the website will receive no house values")
def no_house(home):
    assert not HOUSE & set(live(home))


@then("the website will receive nothing")
def nothing(home):
    assert home.website.requests == []


@then("the website will receive the house values without grid power")
def house_without_grid(home):
    assert HOUSE - {"grid"} <= set(live(home))
    assert "grid" not in live(home)


@then(parsers.parse('the website will receive the fault "{text}"'))
def reported_fault(home, text):
    assert live(home)["status"] == {"faults": [text]}


@then("the website will receive the house values without a fault list")
def no_fault_list(home):
    assert HOUSE - {"status"} <= set(live(home))
    assert "status" not in live(home)


@then(parsers.parse("the website will receive only {solar:d} W solar"))
def only_latest(home, solar):
    assert live(home)["pv"] == solar


@then("the website will receive that reading")
def reading_received(home):
    assert live(home)["pv"] == 4000


@then("the log will name the refusal")
def log_names_refusal(caplog):
    assert "website: refused with HTTP 401" in caplog.text
