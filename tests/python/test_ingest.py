import json
from datetime import UTC, date, datetime, timedelta

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tests.python.website import TABLES, instant, rows

scenarios("../../features/ingest.feature")

TOKEN = "secret-token"
BUCKET_TIME = "2026-06-01T10:00:00Z"
VALID_DAY = {"date": "2026-05-31", "pv_kwh": 28.4}


@pytest.fixture
def sent():
    """The last payload and reply."""
    return {}


@pytest.fixture
def deliver(website, database, sent):
    def send(payload, token=TOKEN):
        sent["payload"] = payload
        sent["status"], sent["body"] = website.post(payload, token)

    return send


@pytest.fixture
def store(deliver, sent):
    """Delivers a payload a scenario takes as given."""

    def accepted_delivery(payload):
        deliver(payload)
        assert sent["status"] == 200, sent["body"]

    return accepted_delivery


@given(parsers.parse('the website was set up with the sender token "{token}"'))
def website_with_token(website, token):
    website.set_token(token)


@given("nothing had been stored")
@then("nothing will be stored")
def nothing_stored(database):
    for table in TABLES:
        assert rows(database, f"SELECT COUNT(*) FROM {table}") == [(0,)], table


@given(parsers.parse('a sender had delivered the bucket "{at}" with pv {pv:d}'))
def delivered_bucket(store, at, pv):
    store({"buckets": [{"time": at, "pv": pv}]})


@given(parsers.parse('the bucket "{at}" had been stored with pv_a {pv_a:d} and pv {pv:d}'))
def stored_bucket(store, at, pv_a, pv):
    store({"buckets": [{"time": at, "pv_a": pv_a, "pv": pv}]})


@given(parsers.parse('house pv {pv:d} and car soc {soc:d} had been stored at "{at}"'))
def stored_house_and_car(store, pv, soc, at):
    store({"live": {"time": at, "pv": pv, "car": {"soc": soc}}})


@given(parsers.parse('house pv {pv:d} had been stored at "{at}"'))
def stored_house(store, pv, at):
    store({"live": {"time": at, "pv": pv}})


@when(parsers.parse('a sender delivers with token "{token}":'))
def deliver_table(deliver, token, datatable, sent):
    payload = {}
    for part, at, field, value in datatable[1:]:
        entry = {"date" if part == "day" else "time": at, field: float(value)}
        payload[part if part == "live" else f"{part}s"] = entry if part == "live" else [entry]
    sent["table"] = datatable[1:]
    deliver(payload, token)


@given(parsers.parse('house pv {pv:d} and grid {grid:d} had been stored at "{at}"'))
def stored_pv_and_grid(store, pv, grid, at):
    store({"live": {"time": at, "pv": pv, "grid": grid}})


@given(parsers.parse('car soc {soc:d} had been stored at "{at}"'))
def stored_car(store, soc, at):
    store({"live": {"time": at, "car": {"soc": soc}}})


@given(parsers.parse('the fault "{fault}" had been stored at "{at}"'))
def stored_fault(store, fault, at):
    store({"live": {"time": at, "status": {"faults": [fault]}}})


@when(parsers.parse('a sender delivers house pv {pv:d} and consumption {consumption:d} at "{at}"'))
def deliver_pv_and_consumption(deliver, pv, consumption, at):
    deliver({"live": {"time": at, "pv": pv, "consumption": consumption}})


@when(parsers.parse('a sender delivers that the car is unplugged at "{at}"'))
def deliver_unplugged(deliver, at):
    deliver({"live": {"time": at, "car": {"connected": False}}})


@when(parsers.parse('a sender delivers an empty fault list at "{at}"'))
def deliver_no_fault(deliver, at):
    deliver({"live": {"time": at, "status": {"faults": []}}})


@when("the sender delivers the same payload again")
def deliver_again(deliver, sent):
    deliver(sent["payload"])


@when("a sender delivers a valid payload with no token")
def deliver_without_token(deliver):
    deliver({"days": [VALID_DAY]}, None)


@when(parsers.parse('a sender delivers a valid payload with token "{token}"'))
def deliver_with_token(deliver, token):
    deliver({"days": [VALID_DAY]}, token)


def defect_payload(defect):
    later = datetime.now(UTC) + timedelta(hours=1)
    return {
        'a bucket with pv "4 kW"': {"buckets": [{"time": BUCKET_TIME, "pv": "4 kW"}]},
        'a day dated "2027-02-29"': {"days": [VALID_DAY, {"date": "2027-02-29"}]},
        "a live time one hour in the future": {"live": {"time": f"{later:%Y-%m-%dT%H:%M:%SZ}"}},
    }[defect]


@when(parsers.parse("a sender delivers a payload with a valid day and {defect}"))
def deliver_defect(deliver, defect):
    deliver({"days": [VALID_DAY], **defect_payload(defect)})


@when(parsers.parse("a sender delivers that bucket with only pv {pv:d}"))
def deliver_bucket_pv(deliver, pv):
    deliver({"buckets": [{"time": BUCKET_TIME, "pv": pv}]})


@when(parsers.parse('a sender delivers only house pv {pv:d} at "{at}"'))
@when(parsers.parse('a sender delivers house pv {pv:d} at "{at}"'))
def deliver_house(deliver, pv, at):
    deliver({"live": {"time": at, "pv": pv}})


@then("the request will be accepted")
def accepted(sent):
    assert (sent["status"], sent["body"]) == (200, {"status": "ok"})


@then("the request will be refused as unauthorised")
def unauthorised(sent):
    assert sent["status"] == 401


@then("the request will be refused as invalid")
def invalid(sent):
    assert sent["status"] == 400


@then("the reply will not reveal internal details")
def generic_reply(sent):
    assert sent["body"] == {"error": "invalid payload"}


def stored_live(database, field):
    found = rows(database, "SELECT value, time FROM live WHERE field = %s", field)
    return [(json.loads(value), time) for value, time in found]


def stored_column(database, part, at, field):
    if part == "live":
        return [value for value, time in stored_live(database, field) if time == instant(at)]
    table, key = ("days", "date") if part == "day" else ("buckets", "time")
    value = date.fromisoformat(at) if part == "day" else instant(at)
    found = rows(database, f"SELECT {field} FROM {table} WHERE {key} = %s", value)
    return [column for (column,) in found]


@then("the website will hold these values")
def holds_values(database, sent):
    for part, at, field, value in sent["table"]:
        assert stored_column(database, part, at, field) == [float(value)]


@then(parsers.parse('the website will hold one bucket "{at}" with pv {pv:d}'))
def holds_one_bucket(database, at, pv):
    assert rows(database, "SELECT time, pv FROM buckets") == [(instant(at), pv)]


@then(parsers.parse("the bucket will hold pv_a {pv_a:d} and pv {pv:d}"))
def bucket_holds(database, pv_a, pv):
    assert rows(database, "SELECT pv_a, pv FROM buckets") == [(pv_a, pv)]


def shows(database, field, value, at):
    """Compares the stored JSON text, so that 0, false and [] keep their types."""
    found = rows(database, "SELECT value, time FROM live WHERE field = %s", field)
    assert found == [(json.dumps(value), instant(at))]


@then(parsers.parse('the house will show {field:w} {value:d} as of "{at}"'))
def house_shows(database, field, value, at):
    shows(database, field, value, at)


@then(parsers.parse('the house will show the fault "{fault}" as of "{at}"'))
def house_shows_fault(database, fault, at):
    shows(database, "faults", [fault], at)


@then(parsers.parse('the house will show no fault as of "{at}"'))
def house_shows_no_fault(database, at):
    shows(database, "faults", [], at)


@then(parsers.parse('the car will show soc {soc:d} as of "{at}"'))
def car_shows(database, soc, at):
    shows(database, "car.soc", soc, at)


@then(parsers.parse('the car will show unplugged as of "{at}"'))
def car_shows_unplugged(database, at):
    shows(database, "car.connected", False, at)
