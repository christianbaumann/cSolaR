"""Every file a page links must exist."""

import re
import urllib.request

import pytest

from tests.python.portal import Browser, set_password
from tests.python.website import TIMEOUT, Website

pytestmark = pytest.mark.db


@pytest.fixture
def browser(website, database):
    website.set_token("unused")
    set_password(database)
    return Browser(website)


def linked_files(body):
    return set(re.findall(r'(?:src|href)="(assets/[^"]+|manifest\.webmanifest)"', body))


@pytest.mark.parametrize("path", ["login.php", "", "reports.php"])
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
