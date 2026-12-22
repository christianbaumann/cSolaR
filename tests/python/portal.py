"""A visitor's browser and the admin's account tool."""

import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request

from tests.python.website import ROOT, TIMEOUT, execute_script

PASSWORD = "sonnenblume-2026"
COOKIE = "csolar_session"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


class Page:
    def __init__(self, response):
        self.status = response.status
        self.headers = response.headers
        self.body = response.read().decode()

    @property
    def token(self):
        return re.search(r'name="csrf" value="([0-9a-f]+)"', self.body)[1]


class Browser:
    """Keeps the cookie itself: a real jar would not send a Secure cookie over http."""

    def __init__(self, website):
        self.website = website
        self.base = website.base
        self.cookie = None

    def request(self, path, form=None):
        """One request, without following a redirect."""
        data = None if form is None else urllib.parse.urlencode(form, doseq=True).encode()
        headers = {} if self.cookie is None else {"Cookie": f"{COOKIE}={self.cookie}"}
        request = urllib.request.Request(self.base + path, data, headers)
        try:
            with OPENER.open(request, timeout=TIMEOUT) as response:
                page = Page(response)
        except urllib.error.HTTPError as error:
            page = Page(error)
        self.remember(page)
        return page

    def remember(self, page):
        for header in page.headers.get_all("Set-Cookie") or []:
            name, _, value = header.partition(";")[0].partition("=")
            if name == COOKIE:
                self.cookie = None if value in ("", "deleted") else value

    def open(self, path=""):
        """Like a browser: follows redirects and keeps the final path."""
        page = self.request(path)
        return self.follow(page, path)

    def follow(self, page, path):
        while page.status in (302, 303):
            path = page.headers["Location"].removeprefix("./")
            page = self.request(path)
        page.path = path
        return page

    def log_in(self, name="anna", password=PASSWORD):
        form = {"csrf": self.request("login.php").token, "username": name, "password": password}
        return self.follow(self.request("login.php", form), "login.php")

    def log_out(self):
        form = {"csrf": self.open().token}
        return self.follow(self.request("logout.php", form), "logout.php")


def shows_login(page):
    return page.path.startswith("login.php") and 'name="password"' in page.body


def shows_start(page):
    return page.path == "" and page.status == 200 and 'action="logout.php"' in page.body


def create_user(name, password):
    command = ["php", str(ROOT / "tools/create_user.php"), name]
    return subprocess.run(
        command, input=f"{password}\n", capture_output=True, text=True, timeout=TIMEOUT
    )


def set_password(database, name="anna", password=PASSWORD):
    result = create_user(name, password)
    assert result.returncode == 0, result.stderr
    execute_script(database, result.stdout)
    return result.stdout
