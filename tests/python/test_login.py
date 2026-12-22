from datetime import UTC, datetime, timedelta

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tests.python.portal import Browser, set_password, shows_login, shows_start

scenarios("../../features/login.feature")


@pytest.fixture
def devices(website):
    """One browser per device a scenario names."""
    found = {}
    return lambda name="laptop": found.setdefault(name, Browser(website))


@pytest.fixture
def shown():
    return {}


@given(parsers.parse('the account "{name}" had been created with password "{password}"'))
def account(website, database, name, password):
    website.set_token("unused")
    set_password(database, name, password)


@given("the visitor had not logged in")
@given("Anna had not logged in")
def not_logged_in(devices):
    assert devices().cookie is None


@given("Anna had last used the portal 89 days ago")
def used_long_ago(devices, database):
    assert shows_start(devices().log_in())
    then_ = datetime.now(UTC) - timedelta(days=89)
    with database.cursor() as cursor:
        cursor.execute("UPDATE sessions SET last_used = %s", (then_.replace(tzinfo=None),))


@given("Anna had logged in on her phone and on her laptop")
def logged_in_twice(devices):
    assert shows_start(devices("phone").log_in())
    assert shows_start(devices("laptop").log_in())


@given("Anna had logged in on her phone")
def logged_in_on_phone(devices):
    assert shows_start(devices("phone").log_in())


@given(parsers.parse('the admin had set her password to "{password}"'))
def new_password(database, password):
    set_password(database, password=password)


@given(
    parsers.parse("{count:d} logins had failed from the home connection within {minutes:d} minutes")
)
def failed_logins(devices, count, minutes):
    for _ in range(count):
        assert "ist falsch" in devices("other").log_in(password="falsch-geraten").body


@when("the visitor opens the start page")
@when("she opens the start page")
def open_start(devices, shown):
    shown["page"] = devices().open()


@when("she opens the start page on her phone")
def open_on_phone(devices, shown):
    shown["page"] = devices("phone").open()


@when(parsers.parse('she logs in as "{name}" with password "{password}"'))
@when(parsers.parse('the visitor logs in as "{name}" with password "{password}"'))
def log_in_as(devices, shown, name, password):
    shown["page"] = devices().log_in(name, password)


@when(parsers.parse('Anna logs in with password "{password}"'))
def anna_logs_in(devices, shown, password):
    shown["page"] = devices().log_in(password=password)


@when("she logs out on the laptop")
def log_out(devices, shown):
    shown["page"] = devices("laptop").log_out()


@then("the login page will be shown")
def login_page(shown):
    assert shows_login(shown["page"])


@then("the start page will be shown")
def start_page(shown):
    assert shows_start(shown["page"])


@then(parsers.parse('the message "{message}" will be shown'))
def message_shown(shown, message):
    assert message in shown["page"].body


@then("the laptop will be sent to the login page")
def laptop_login(devices, shown):
    assert shows_login(shown["page"])
    assert shows_login(devices("laptop").open())


@then("the phone will still show the start page")
def phone_start(devices):
    assert shows_start(devices("phone").open())
