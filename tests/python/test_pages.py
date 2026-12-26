"""Every file a page links or loads must exist, and only a valid form changes the settings."""

import re
import urllib.request

import pytest

from tests.python.portal import Browser, set_password
from tests.python.website import ROOT, TIMEOUT, Website, rows

pytestmark = pytest.mark.db


@pytest.fixture
def browser(website, database):
    website.set_token("unused")
    set_password(database)
    return Browser(website)


def linked_files(body):
    return set(re.findall(r'(?:src|href)="(assets/[^"]+|manifest\.webmanifest)"', body))


@pytest.mark.parametrize("path", ["login.php", "", "reports.php", "settings.php"])
def test_every_linked_file_is_served(browser, path):
    if path != "login.php":
        browser.log_in()

    found = linked_files(browser.request(path).body)

    assert "assets/app.css" in found
    for file in found:
        with urllib.request.urlopen(browser.base + file, timeout=TIMEOUT) as response:
            assert response.status == 200, file


def test_the_public_folder_may_have_any_name(database, tmp_path):
    """Shared hosts often name the document root, for example after a subpath."""
    renamed = Website(tmp_path, public="solar")
    renamed.set_token("unused")
    set_password(database)
    browser = Browser(renamed)
    browser.log_in()

    body = browser.request("").body

    renamed.stop()
    assert 'class="icon icon-house"' in body


def test_every_layout_has_its_script_and_style():
    """The overview loads the script by the layout's name, so no page links it."""
    layouts = [path.stem for path in (ROOT / "web/src/View/flow").glob("*.php")]

    assert {"ring", "star"} <= set(layouts)
    for layout in layouts:
        for kind in ("js", "css"):
            assert (ROOT / f"web/public/assets/flow/{layout}.{kind}").is_file(), layout


def stored_choices(database):
    return rows(database, "SELECT user, flow_phone, flow_desktop FROM preferences")


def save(browser, **fields):
    form = {"flow_phone": "ring", "flow_desktop": "ring"}
    form["csrf"] = browser.open("settings.php").token
    return browser.request("settings.php", form | fields)


def test_a_valid_form_is_stored_and_reloads_the_page(browser, database):
    browser.log_in()

    page = save(browser, flow_desktop="star")

    assert (page.status, page.headers["Location"]) == (303, "settings.php")
    assert stored_choices(database) == [("anna", "ring", "star")]


@pytest.mark.parametrize(
    "fields",
    [
        {"csrf": ""},
        {"csrf": "0" * 64},
        {"flow_phone": "spiral"},
        {"flow_desktop": "../star"},
        {"flow_phone[]": "ring"},
    ],
)
def test_a_forged_or_unknown_choice_changes_nothing(browser, database, fields):
    browser.log_in()
    save(browser, flow_phone="star")

    page = save(browser, **fields)

    assert page.status == 400
    assert stored_choices(database) == [("anna", "star", "ring")]


def test_a_post_without_a_login_changes_nothing(browser, database):
    form = {"csrf": "forged", "flow_phone": "ring", "flow_desktop": "ring"}

    page = browser.request("settings.php", form)

    assert (page.status, page.headers["Location"]) == (302, "login.php")
    assert stored_choices(database) == []


def test_a_stored_layout_that_is_gone_shows_the_star(browser, database):
    browser.log_in()
    database.cursor().execute("INSERT INTO preferences VALUES ('anna', 'gone', 'gone')")

    body = browser.request("").body

    assert re.findall(r'data-layout="(\w+)"', body) == ["star"]
