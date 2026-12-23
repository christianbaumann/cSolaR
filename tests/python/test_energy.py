"""The energy read API as a logged-in browser sees it."""

import json

import pytest

from tests.python.portal import Browser, set_password

pytestmark = pytest.mark.db


@pytest.fixture
def browser(website, database):
    website.set_token("unused")
    set_password(database)
    browser = Browser(website)
    browser.log_in()
    return browser


def test_it_answers_the_bars_of_the_period(browser):
    page = browser.request("api/energy.php?period=last7")
    report = json.loads(page.body)

    assert (page.status, report["unit"], len(report["bars"])) == (200, "day", 7)
    assert (report["previous"], report["next"]) == (False, False)
    assert set(report["sums"].values()) == {None}


@pytest.mark.parametrize("query", ["", "period=decade", "period=month&back=-1", "period[]=month"])
def test_a_bad_period_is_refused_without_details(browser, query):
    page = browser.request(f"api/energy.php?{query}")

    assert (page.status, page.body) == (400, '{"error":"invalid period"}')
