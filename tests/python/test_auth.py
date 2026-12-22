"""Rules of the login that the scenarios do not spell out."""

import hashlib

import pytest

from tests.python.portal import PASSWORD, Browser, set_password, shows_login, shows_start
from tests.python.website import rows

pytestmark = pytest.mark.db

EXPIRED = "Die Seite war abgelaufen. Bitte erneut anmelden."
# Reachable without a session, each for its own reason.
OPEN = ("login.php", "logout.php", "api/ingest.php")
PROBE = """<?php
require __DIR__ . '/../../src/bootstrap.php';
cSolaR\\Http\\Portal::open(__DIR__ . '/../../src/config.php')->requireApiLogin();
echo '{"secret":"household"}';
"""


@pytest.fixture
def browser(website, database):
    website.set_token("unused")
    (website.web / "public/api/probe.php").write_text(PROBE)
    set_password(database)
    return Browser(website)


def public_scripts(website):
    public = website.web / "public"
    return sorted(str(path.relative_to(public)) for path in public.rglob("*.php"))


def test_every_other_script_needs_a_login(browser, website):
    protected = [path for path in public_scripts(website) if path not in OPEN]

    assert "index.php" in protected
    for path in protected:
        assert browser.request(path).status in (302, 401), path


def test_an_api_refuses_without_data(browser):
    page = browser.request("api/probe.php")

    assert (page.status, page.body) == (401, '{"error":"unauthorised"}')
    assert page.headers["Cache-Control"] == "no-store"
    assert browser.cookie is None


def test_an_api_answers_a_logged_in_browser(browser):
    browser.log_in()

    page = browser.request("api/probe.php")

    assert (page.status, page.body) == (200, '{"secret":"household"}')
    assert page.headers["Cache-Control"] == "no-store"


def test_the_ingest_api_sets_no_cookie(browser):
    assert browser.request("api/ingest.php").headers["Set-Cookie"] is None


@pytest.mark.parametrize("path", ["login.php", ""])
def test_pages_are_not_cached(browser, path):
    browser.log_in()

    assert browser.request(path).headers["Cache-Control"] == "no-store"


def cookie_attributes(page):
    header = page.headers.get_all("Set-Cookie")[-1]
    return {part.strip().lower() for part in header.split(";")[1:]}


def test_the_cookie_is_locked_down_and_renewed(browser):
    browser.log_in()

    attributes = cookie_attributes(browser.request(""))

    assert {"secure", "httponly", "samesite=lax", "path=/"} <= attributes
    # PHP counts down from the second the header is built.
    assert attributes & {"max-age=7776000", "max-age=7775999"}


def test_the_cookie_path_follows_the_setting(browser, website):
    website.set_token("unused", base_path="/solar/")

    assert "path=/solar/" in cookie_attributes(browser.request("login.php"))


def test_login_changes_the_session_id_and_stores_only_its_hash(browser, database):
    browser.request("login.php")
    before = browser.cookie

    browser.log_in()

    assert browser.cookie != before
    stored = [row[0] for row in rows(database, "SELECT id_hash FROM sessions")]
    assert stored == [hashlib.sha256(browser.cookie.encode()).hexdigest()]


def test_an_unknown_session_id_is_not_adopted(browser):
    browser.cookie = "chosen-by-someone-else-0123456789"

    browser.request("login.php")

    assert browser.cookie != "chosen-by-someone-else-0123456789"


@pytest.mark.parametrize("token", ["", "0" * 64, ["a"]])
def test_an_outdated_login_form_asks_again(browser, token):
    browser.request("login.php")
    form = {"csrf": token, "username": "anna", "password": PASSWORD}

    page = browser.request("login.php", form)

    assert (page.status, EXPIRED in page.body) == (200, True)
    assert shows_login(browser.open())


@pytest.mark.parametrize("field", ["username", "password"])
def test_a_list_instead_of_text_is_refused(browser, field):
    form = {"username": "anna", "password": PASSWORD, field: ["x"]}
    form["csrf"] = browser.request("login.php").token

    page = browser.request("login.php", form)

    assert (page.status, "ist falsch" in page.body) == (200, True)


def test_logout_needs_a_post(browser):
    browser.log_in()

    browser.request("logout.php")

    assert shows_start(browser.open())


def test_logout_without_the_token_keeps_the_login(browser):
    browser.log_in()

    page = browser.follow(browser.request("logout.php", {"csrf": "forged"}), "logout.php")

    assert EXPIRED in page.body
    assert shows_start(browser.open())


def test_running_the_same_sql_again_keeps_logins(browser, database):
    sql = set_password(database)
    browser.log_in()

    database.cursor().execute(sql)

    assert shows_start(browser.open())


def test_a_removed_user_is_logged_out(browser, database):
    browser.log_in()

    database.cursor().execute("DELETE FROM users WHERE name = 'anna'")

    assert shows_login(browser.open())


def test_a_login_ends_after_90_idle_days(browser, database):
    browser.log_in()
    database.cursor().execute("UPDATE sessions SET last_used = last_used - INTERVAL 91 DAY")

    assert shows_login(browser.open())


@pytest.mark.parametrize("path", ["", "login.php", "api/probe.php"])
def test_a_database_failure_reveals_nothing(browser, database, path):
    browser.log_in()
    database.cursor().execute("DROP TABLE sessions")

    page = browser.request(path)

    assert page.status == 500
    assert "sessions" not in page.body and "household" not in page.body


def test_blocked_logins_do_not_extend_the_block(browser, database):
    for _ in range(12):
        page = browser.log_in(password="falsch-geraten")

    assert page.status == 429
    assert rows(database, "SELECT COUNT(*) FROM login_failures") == [(10,)]


def test_a_successful_login_clears_the_failures(browser, database):
    browser.log_in(password="falsch-geraten")

    browser.log_in()

    assert rows(database, "SELECT COUNT(*) FROM login_failures") == [(0,)]


def test_the_log_names_only_existing_accounts(browser, website):
    browser.log_in(password="falsch-geraten")
    browser.log_in("mallory-typed-secret", "noch-ein-geheimnis")

    log = website.log.read_text()

    assert "login failed: 127.0.0.1 user anna" in log
    assert "login failed: 127.0.0.1 user unknown" in log
    assert not any(text in log for text in ("mallory", "geheimnis", "falsch-geraten"))


@pytest.mark.parametrize("path", ["login.php", "logout.php"])
def test_a_post_from_another_site_keeps_the_login(browser, path):
    """Such a POST arrives without the SameSite=Lax cookie, so a new one must not replace it."""
    page = Browser(browser.website).request(path, {"csrf": "forged"})

    assert page.headers["Location"] == "login.php?expired"
    assert page.headers["Set-Cookie"] is None


@pytest.mark.parametrize(
    "path, form", [("", None), ("api/probe.php", None), ("logout.php", {"csrf": "forged"})]
)
def test_a_refused_stale_cookie_is_not_replaced(browser, path, form):
    browser.cookie = "expired-session-0123456789"

    assert browser.request(path, form).headers["Set-Cookie"] is None


def test_abandoned_login_pages_are_pruned(browser, database):
    browser.request("login.php")
    database.cursor().execute("UPDATE sessions SET last_used = last_used - INTERVAL 61 MINUTE")

    Browser(browser.website).request("login.php")

    assert rows(database, "SELECT COUNT(*) FROM sessions") == [(1,)]
