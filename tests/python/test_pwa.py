"""What a phone fetches to install the portal, without a login."""

import json
import struct
import urllib.request

import pytest

from tests.python.website import TIMEOUT

APPLE_ICON = "assets/icons/apple-touch-icon.png"


def fetch(website, path):
    # A redirect to the login page would answer with HTML, which no assertion accepts.
    with urllib.request.urlopen(website.base + path, timeout=TIMEOUT) as response:
        assert response.url == website.base + path
        return response.read()


def size_of(png):
    assert png.startswith(b"\x89PNG")
    return "x".join(str(side) for side in struct.unpack(">II", png[16:24]))


@pytest.fixture
def manifest(website):
    return json.loads(fetch(website, "manifest.webmanifest"))


def test_the_manifest_works_below_any_path(manifest):
    assert (manifest["start_url"], manifest["scope"]) == ("./", "./")
    described = (manifest["name"], manifest["display"], manifest["lang"])
    assert described == ("cSolaR", "standalone", "de")
    assert not [icon for icon in manifest["icons"] if icon["src"].startswith(("/", "http"))]


def test_every_icon_has_the_declared_size(website, manifest):
    found = {(icon["sizes"], icon["purpose"]) for icon in manifest["icons"]}

    assert found == {("192x192", "any"), ("512x512", "any"), ("512x512", "maskable")}
    for icon in manifest["icons"]:
        assert size_of(fetch(website, icon["src"])) == icon["sizes"]
    assert size_of(fetch(website, APPLE_ICON)) == "180x180"


def test_the_service_worker_keeps_no_data(website):
    script = fetch(website, "sw.js").decode()

    assert "'fetch'" not in script and "caches" not in script
