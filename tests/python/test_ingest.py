from datetime import UTC, date, datetime, timedelta

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tests.python.website import TABLES, Website, connect, instant, reset_tables

scenarios("../../features/ingest.feature")

TOKEN = "secret-token"
BUCKET_TIME = "2026-06-01T10:00:00Z"
VALID_DAY = {"date": "2026-05-31", "pv_kwh": 28.4}


@pytest.fixture(scope="module")
def website(tmp_path_factory):
    site = Website(tmp_path_factory.mktemp("site"))
    yield site
    site.stop()


@pytest.fixture
def database():
    connection = connect()
    reset_tables(connection)
    yield connection
    connection.close()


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


def rows(database, sql, *values):
    with database.cursor() as cursor:
        cursor.execute(sql, values)
        return list(cursor.fetchall())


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


@then("the website will hold these values")
def holds_values(database, sent):
    sources = {"live": "live_house WHERE time", "bucket": "buckets WHERE time"}
    for part, at, field, value in sent["table"]:
        key = date.fromisoformat(at) if part == "day" else instant(at)
        source = sources.get(part, "days WHERE date")
        assert rows(database, f"SELECT {field} FROM {source} = %s", key) == [(float(value),)]


@then(parsers.parse('the website will hold one bucket "{at}" with pv {pv:d}'))
def holds_one_bucket(database, at, pv):
    assert rows(database, "SELECT time, pv FROM buckets") == [(instant(at), pv)]


@then(parsers.parse("the bucket will hold pv_a {pv_a:d} and pv {pv:d}"))
def bucket_holds(database, pv_a, pv):
    assert rows(database, "SELECT pv_a, pv FROM buckets") == [(pv_a, pv)]


@then(parsers.parse('the house will show pv {pv:d} as of "{at}"'))
def house_shows(database, pv, at):
    assert rows(database, "SELECT pv, time FROM live_house") == [(pv, instant(at))]


@then(parsers.parse('the car will show soc {soc:d} as of "{at}"'))
def car_shows(database, soc, at):
    assert rows(database, "SELECT soc, time FROM live_car") == [(soc, instant(at))]


@then(parsers.parse('the car charge level will date from "{at}"'))
def charge_level_time(database, at):
    assert rows(database, "SELECT soc_time FROM live_car") == [(instant(at),)]
