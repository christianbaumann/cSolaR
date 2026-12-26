from urllib.parse import urlsplit

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tests.python.ftps import PASSWORD, Host, certificate
from tests.python.hosting import ADDRESS, BUILD_TIMEOUT, EXISTING, Hosting
from tests.python.publisher import TARGET, Publisher
from tests.python.website import ROOT, connect, reset_tables

scenarios("../../features/deploy.feature")

# The first run of a hosting test builds its image.
pytestmark = pytest.mark.timeout(BUILD_TIMEOUT)


@pytest.fixture(scope="module")
def keys(tmp_path_factory):
    return certificate(tmp_path_factory.mktemp("keys"))


@pytest.fixture
def publisher(tmp_path):
    return Publisher(tmp_path / "repository")


@pytest.fixture
def start_host(tmp_path, publisher, keys):
    """Starts the fake web host and points the publish settings at it."""
    started = []

    def start(encrypted=True, folder=True):
        root = tmp_path / "host"
        (root / TARGET if folder else root).mkdir(parents=True)
        started.append(Host(root, keys[1] if encrypted else None))
        publisher.settings(started[-1].address)
        return started[-1]

    yield start
    for host in started:
        host.stop()


@pytest.fixture
def trusted(keys):
    return {"certificate": keys[0]}


@given("a web host that offers encrypted uploads", target_fixture="host")
def encrypted_host(start_host):
    return start_host()


@given("a web host without encryption", target_fixture="host")
def plain_host(start_host):
    return start_host(encrypted=False)


@given("a web host whose certificate is not trusted", target_fixture="host")
def untrusted_host(start_host, trusted):
    trusted.clear()
    return start_host()


@given("a web host without the target folder", target_fixture="host")
def host_without_folder(start_host):
    return start_host(folder=False)


@given(parsers.parse('a web host that rejects the file "{name}"'), target_fixture="host")
def rejecting_host(start_host, name):
    host = start_host()
    host.handler.rejected = name
    return host


@given("the web host had its own settings file", target_fixture="kept")
def host_settings(start_host):
    return start_host(), f"{TARGET}/src/config.php"


@given("the web host had held a file of its own", target_fixture="kept")
def host_file(start_host):
    return start_host(), f"{TARGET}/public/own.txt"


@pytest.fixture
def host(request):
    return request.getfixturevalue("kept")[0]


@given("a page had been changed without committing it")
def uncommitted_change(publisher):
    (publisher.root / "web/public/index.php").write_text("<?php // unfinished\n")


@when("the website is published", target_fixture="result")
def published(publisher, host, trusted, request):
    if "kept" in request.fixturenames:
        path = host.root / request.getfixturevalue("kept")[1]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("only on the host")
    return publisher.publish(**trusted)


@then("the host will hold every committed page and code file")
def holds_the_website(publisher, host, result):
    assert result.returncode == 0, result.stderr
    assert host.files() == publisher.website_files()


@then("the host will hold no database file")
def holds_no_schema(host):
    assert not [name for name in host.files() if name.endswith(".sql")]


@then("publishing will fail")
def failed(result):
    assert result.returncode != 0


@then("the password will not have been sent")
def password_kept(host):
    assert "PASS" not in host.handler.commands
    assert host.files() == {}


@then("nothing will be uploaded")
def nothing_uploaded(host):
    assert "STOR" not in host.handler.commands
    assert host.files() == {}


@then("the host's settings file will be unchanged")
@then("that file will still be on the host")
def still_there(kept, result):
    host, path = kept
    assert result.returncode == 0, result.stderr
    assert (host.root / path).read_text() == "only on the host"


@then(parsers.parse('the message will name "{name}"'))
def names_the_file(result, name):
    assert name in result.stderr


@pytest.mark.parametrize("target", ["", "/", "./", "/.", "..", "./.", "cSolaR/.", "cSolaR/.."])
def test_no_target_folder_means_no_connection(publisher, start_host, target):
    host = start_host()
    publisher.settings(host.address, target)

    result = publisher.publish()

    assert (result.returncode, host.handler.commands) == (1, [])


def test_a_target_not_named_means_no_connection(publisher, start_host):
    host = start_host()
    (publisher.root / "local/deploy.env").write_text(f"DEPLOY_HOST={host.address}\n")

    result = publisher.publish()

    assert (result.returncode, host.handler.commands) == (1, [])


@pytest.fixture
def login_host(publisher, start_host):
    """The FTP login starts in the portal's folder."""
    host = start_host(folder=False)
    publisher.settings(host.address, ".")
    return host


def test_the_login_folder_takes_the_website(publisher, login_host, keys):
    first = publisher.publish(certificate=keys[0])
    again = publisher.publish(certificate=keys[0])

    assert (first.returncode, again.returncode) == (0, 0), first.stderr + again.stderr
    assert login_host.files() == publisher.website_files("")
    listing = [f"web/{name}" for name in publisher.website_files("")]
    assert sorted(again.stdout.split()) == sorted(listing)


@pytest.mark.parametrize("name", ["index.php", "index.html", "INDEX.HTM"])
def test_a_website_in_the_login_folder_is_left_alone(publisher, login_host, keys, name):
    (login_host.root / name).write_text("existing website")

    result = publisher.publish(certificate=keys[0])

    assert result.returncode == 1
    assert "holds another website" in result.stderr
    assert login_host.files() == {name: b"existing website"}


def refuse_listing(handler, path):
    handler.respond("550 Not allowed.")


def test_a_login_folder_that_cannot_be_listed_is_named(publisher, login_host, keys):
    login_host.handler.ftp_NLST = refuse_listing

    result = publisher.publish(certificate=keys[0])

    assert_stopped_with(result, login_host, "cannot list the login folder on")


def test_a_failed_upload_to_the_login_folder_names_the_file(publisher, login_host, keys):
    login_host.handler.rejected = "public/index.php"

    result = publisher.publish(certificate=keys[0])

    assert result.returncode == 1
    assert "upload failed at public/index.php," in result.stderr


@pytest.mark.parametrize("name", ["deploy.env", "deploy.netrc"])
def test_a_missing_setting_means_no_connection(publisher, start_host, name):
    host = start_host()
    (publisher.root / "local" / name).unlink()

    result = publisher.publish()

    assert (result.returncode, host.handler.commands) == (1, [])


def test_a_password_file_others_can_read_is_refused(publisher, start_host):
    host = start_host()
    (publisher.root / "local/deploy.netrc").chmod(0o644)

    result = publisher.publish()

    assert (result.returncode, host.handler.commands) == (1, [])


def test_an_untracked_file_stops_publishing(publisher, start_host, keys):
    host = start_host()
    (publisher.root / "web/public/new.php").write_text("<?php\n")

    result = publisher.publish(certificate=keys[0])

    assert (result.returncode, host.handler.commands) == (1, [])


@pytest.mark.parametrize("name", ["public/a#b.js", "public/a b.js", "src/config.php#x"])
def test_a_file_name_the_upload_would_change_is_refused(publisher, start_host, keys, name):
    host = start_host()
    (publisher.root / "web" / name).write_text("//")
    publisher.commit()

    result = publisher.publish(certificate=keys[0])

    assert (result.returncode, host.handler.commands) == (1, [])
    assert name in result.stderr


@pytest.mark.parametrize("name", ['a"b.js', "a\\b.js", "a\tb.js"])
def test_a_file_name_git_quotes_is_refused(publisher, start_host, keys, name):
    host = start_host()
    (publisher.root / "web/public" / name).write_text("//")
    publisher.commit()

    result = publisher.publish(certificate=keys[0])

    assert (result.returncode, host.handler.commands) == (1, [])


def test_a_repository_folder_with_brackets_publishes(tmp_path, keys):
    publisher = Publisher(tmp_path / "solar [1] {a,b}")
    (tmp_path / "host" / TARGET).mkdir(parents=True)
    host = Host(tmp_path / "host", keys[1])
    publisher.settings(host.address)

    result = publisher.publish(certificate=keys[0])
    host.stop()

    assert result.returncode == 0, result.stderr
    assert host.files() == publisher.website_files()


def stage(name):
    """Access rules 0, code 1, pages 2."""
    if name.endswith((".htaccess", ".user.ini")):
        return 0
    return 1 if name.startswith("web/src/") else 2


def test_access_rules_arrive_before_code_and_code_before_pages(publisher, start_host, keys):
    start_host()

    listing = publisher.publish(certificate=keys[0]).stdout.split()

    stages = [stage(name) for name in listing]
    assert stages == sorted(stages)
    assert len(listing) == len(publisher.website_files())


@pytest.fixture(scope="module")
def hosting(tmp_path_factory):
    connection = connect()
    reset_tables(connection)
    connection.close()
    site = Hosting(tmp_path_factory.mktemp("htdocs"))
    yield site
    site.stop()


@pytest.mark.db
@pytest.mark.parametrize("path", ["", "/api", "/assets", "/assets/icons"])
@pytest.mark.parametrize("secure", [True, False])
def test_no_address_reveals_the_public_folder(hosting, path, secure):
    _, location, _ = hosting.request(f"/cSolaR{path}", secure=secure)

    assert "public" not in (location or "")


@pytest.mark.db
def test_every_published_asset_can_be_fetched(hosting):
    public = ROOT / "web/public"
    names = [str(path.relative_to(public)) for path in (public / "assets").rglob("*.*")]
    names += ["manifest.webmanifest", "sw.js"]

    assert [name for name in names if hosting.request(f"/cSolaR/{name}")[0] != 200] == []


@pytest.mark.db
def test_a_delivery_over_https_reaches_the_portal(hosting):
    status, _, body = hosting.request("/cSolaR/api/ingest.php", body="{}")

    assert (status, body) == (200, '{"status":"ok"}')


@given(parsers.parse('the portal had been published under "/cSolaR/"'))
def published_portal(hosting):
    assert hosting.addresses


@when(parsers.parse('a visitor requests "{path}"'), target_fixture="answer")
@when(parsers.parse('a visitor opens "{path}" over HTTPS'), target_fixture="answer")
def requested(hosting, path):
    return hosting.request(path)


@when(parsers.parse('a visitor opens "{path}" without encryption'), target_fixture="answer")
def requested_unencrypted(hosting, path):
    return hosting.request(path, secure=False)


@when(parsers.parse('data is delivered to "{path}" without encryption'), target_fixture="answer")
def delivered_unencrypted(hosting, path):
    return hosting.request(path, secure=False, body="{}")


@then("the request will be refused")
def refused(answer):
    assert answer[0] in (403, 404)


@then("the login page will be shown")
def login_page(hosting, answer):
    status, location, _ = answer
    assert (status, location) == (302, "login.php")
    status, _, body = hosting.request(f"/cSolaR/{location}")
    assert (status, 'name="password"' in body) == (200, True)


@then("they will be sent to the same page over HTTPS")
def sent_to_https(hosting, answer):
    status, location, _ = answer
    assert (status, location) == (301, f"https://{ADDRESS}/cSolaR/")
    assert hosting.request(urlsplit(location).path)[1] == "login.php"


@then("the delivery will be refused without a redirect")
def refused_without_redirect(answer):
    assert answer[:2] == (403, None)


@then("the existing website will be shown")
def existing_website(answer):
    assert (answer[0], answer[2]) == (200, EXISTING)


@pytest.mark.db
def test_an_oversized_delivery_is_answered_as_an_error(hosting):
    status, _, body = hosting.request("/cSolaR/api/ingest.php", body="x" * 9_000_000)

    assert (status, body) == (413, '{"error":"payload too large"}')


@pytest.mark.db
@pytest.mark.parametrize("file", ["src/config.php", "src/Settings.php"])
def test_code_is_denied_by_its_own_rule(hosting, file):
    # 404 would only mean that the routing missed it.
    assert hosting.request(f"/cSolaR/{file}")[0] == 403


@pytest.mark.db
def test_a_path_behind_a_page_does_not_run_it(hosting):
    assert hosting.request("/cSolaR/index.php/x.css")[0] == 404


@pytest.fixture(scope="module")
def cgi_hosting(tmp_path_factory, hosting):
    site = Hosting(tmp_path_factory.mktemp("htdocs-cgi"), cgi=True)
    yield site
    site.stop()


@pytest.mark.db
@pytest.mark.parametrize(
    ("path", "status"),
    [
        ("/cSolaR/", 302),
        ("/cSolaR/login.php", 200),
        ("/cSolaR/sw.js", 200),
        ("/cSolaR/public/login.php", 404),
        ("/cSolaR/src/Settings.php", 403),
        ("/cSolaR/index.php/x.css", 404),
    ],
)
def test_the_portal_works_with_php_as_cgi(cgi_hosting, path, status):
    assert cgi_hosting.request(path)[0] == status


@pytest.mark.db
def test_a_delivery_reaches_the_portal_with_php_as_cgi(cgi_hosting):
    status, _, body = cgi_hosting.request("/cSolaR/api/ingest.php", body="{}")

    assert (status, body) == (200, '{"status":"ok"}')


def assert_stopped_with(result, host, reason):
    assert result.returncode == 1
    assert reason in result.stderr
    assert PASSWORD not in result.stdout + result.stderr
    assert host.files() == {}


def test_a_refused_login_is_named(publisher, start_host, keys):
    host = start_host()
    netrc = publisher.root / "local/deploy.netrc"
    netrc.write_text(netrc.read_text().replace(PASSWORD, "wrong-password"))

    result = publisher.publish(certificate=keys[0])

    assert_stopped_with(result, host, "refused the login: check login and password")
    assert "wrong-password" not in result.stdout + result.stderr


@pytest.mark.parametrize("encrypted", [True, False])
def test_a_missing_encryption_or_trust_is_named(publisher, start_host, encrypted):
    host = start_host(encrypted=encrypted)

    result = publisher.publish()

    assert_stopped_with(result, host, "TLS or certificate failure")


def test_a_missing_target_folder_is_named(publisher, start_host, keys):
    host = start_host(folder=False)

    result = publisher.publish(certificate=keys[0])

    assert_stopped_with(result, host, "the folder cSolaR is missing")


def test_another_failure_names_the_curl_error(publisher, start_host, keys):
    host = start_host()
    publisher.settings("127.0.0.1:1")

    result = publisher.publish(certificate=keys[0])

    assert_stopped_with(result, host, "curl error 7")
