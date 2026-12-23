"""The power read API as a logged-in browser sees it."""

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


def test_it_answers_the_buckets_of_the_range(browser):
    page = browser.request("api/power.php?from=2026-06-20&to=2026-06-21")

    assert (page.status, json.loads(page.body)) == (200, {"buckets": []})


@pytest.mark.parametrize(
    "query",
    [
        "",
        "from[]=2026-06-21&to=2026-06-21",
        "from=2026-02-30&to=2026-02-30",
        "from=2026-06-19&to=2026-06-21",
    ],
)
def test_a_bad_range_is_refused_without_details(browser, query):
    page = browser.request(f"api/power.php?{query}")

    assert (page.status, page.body) == (400, '{"error":"invalid range"}')
