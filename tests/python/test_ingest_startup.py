"""Warnings PHP raises before the endpoint runs, on a server that displays them.

`php -S` ignores .user.ini, so these requests run through php-cgi.
"""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

WEB = Path(__file__).parents[2] / "web"
TOKEN = "secret-token"
NOISY = ("display_errors=1", "display_startup_errors=1", "max_input_vars=1000")


@pytest.fixture
def public(tmp_path):
    shutil.copytree(WEB, tmp_path / "web", ignore=shutil.ignore_patterns("config.php"))
    (tmp_path / "web/src/config.php").write_text(f"<?php return ['api_token' => '{TOKEN}'];\n")
    return tmp_path / "web/public"


def cgi_environment(public, body, script):
    """A urlencoded POST, curl's default, with a wrong token."""
    values = {"REDIRECT_STATUS": "200", "GATEWAY_INTERFACE": "CGI/1.1", "REQUEST_METHOD": "POST"}
    values["SCRIPT_FILENAME"] = str(public / script)
    values["DOCUMENT_ROOT"] = str(public)
    values["CONTENT_TYPE"] = "application/x-www-form-urlencoded"
    values["CONTENT_LENGTH"] = str(len(body))
    return {"PATH": os.environ["PATH"], "HTTP_X_API_TOKEN": "wrong", **values}


def post(public, body, script="api/ingest.php"):
    command = ["php-cgi", *(part for setting in NOISY for part in ("-d", setting))]
    environment = cgi_environment(public, body, script)
    result = subprocess.run(command, input=body, env=environment, capture_output=True, timeout=10)
    headers, _, reply = result.stdout.decode().partition("\r\n\r\n")
    return headers, reply


def test_too_many_input_variables_raise_no_warning(public):
    headers, reply = post(public, b"a&" * 1500)

    assert "Status: 401" in headers
    assert reply == '{"error":"unauthorised"}'


def test_the_login_page_raises_no_warning(public):
    _, reply = post(public, b"a&" * 1500, "login.php")

    assert "Warning" not in reply
