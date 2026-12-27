"""The website under test: a copy of web/ behind `php -S`, with the test database."""

import hashlib
import json
import os
import shutil
import socket
import subprocess
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import pymysql

# Resolved: a checkout reached through a link is the same checkout.
ROOT = Path(__file__).resolve().parents[2]


def database_name(suite, checkout=ROOT):
    """One database per checkout and suite; tests/php/Db/TestDatabase.php hashes alike."""
    digest = hashlib.sha1(str(checkout).encode()).hexdigest()[:8]
    return f"csolar_test_{digest}_{suite}"


# Matches docker-compose.yml.
DATABASE = {"host": "127.0.0.1", "user": "csolar", "password": "csolar-test"}
DATABASE["port"] = int(os.environ.get("CSOLAR_DB_PORT") or 33060)
# playwright.config.js sets the suite of the browser tests.
NAME = database_name(os.environ.get("CSOLAR_SUITE") or "pytest")
TABLES = ("live", "buckets", "days")
ACCOUNT_TABLES = ("users", "sessions", "login_failures", "preferences")
TIMEOUT = 10


def open_connection(database=None):
    return pymysql.connect(
        **DATABASE,
        database=database,
        autocommit=True,
        connect_timeout=TIMEOUT,
        read_timeout=TIMEOUT,
    )


def connect(name=NAME):
    """Creates the database when it is missing."""
    with open_connection() as server, server.cursor() as cursor:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{name}`")
    return open_connection(name)


def reset_tables(connection):
    with connection.cursor() as cursor:
        cursor.execute(f"DROP TABLE IF EXISTS {', '.join(TABLES + ACCOUNT_TABLES)}")
    for schema in sorted((ROOT / "web/sql").glob("*.sql")):
        execute_script(connection, schema.read_text())


def execute_script(connection, script):
    with connection.cursor() as cursor:
        for statement in filter(str.strip, script.split(";")):
            cursor.execute(statement)


def rows(database, sql, *values):
    with database.cursor() as cursor:
        cursor.execute(sql, values)
        return list(cursor.fetchall())


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def wait_for(port, server):
    deadline = time.monotonic() + TIMEOUT
    while server.poll() is None and time.monotonic() < deadline:
        try:
            socket.create_connection(("127.0.0.1", port), timeout=1).close()
            return
        except OSError:
            time.sleep(0.05)
    raise RuntimeError("php -S did not start")


def copy_of_the_site(directory, public):
    web = directory / "web"
    # The developer's config.php stays where it is.
    shutil.copytree(ROOT / "web", web, ignore=shutil.ignore_patterns("config.php"))
    (web / "public").rename(web / public)
    return web


class Website:
    def __init__(self, directory, port=None, public="public"):
        self.web = copy_of_the_site(directory, public)
        port = port or free_port()
        self.base = f"http://127.0.0.1:{port}/"
        self.url = f"{self.base}api/ingest.php"
        self.log = directory / "server.log"
        # Tests rewrite config.php between requests; OPcache would serve the old one for 2 s.
        command = ["php", "-d", "opcache.enable=0", "-S", f"127.0.0.1:{port}"]
        command += ["-t", str(self.web / public)]
        with self.log.open("w") as log:
            self.server = subprocess.Popen(command, stdout=log, stderr=log)
        wait_for(port, self.server)

    def set_token(self, token, **extra):
        dsn = f"mysql:host={DATABASE['host']};port={DATABASE['port']};dbname={NAME};charset=utf8mb4"
        values = {"db_dsn": dsn, "db_user": DATABASE["user"], "api_token": token}
        values |= {"db_password": DATABASE["password"], **extra}
        entries = "".join(f"'{key}' => '{value}', " for key, value in values.items())
        (self.web / "src/config.php").write_text(f"<?php return [{entries}];\n")

    def post(self, payload, token):
        headers = {"Content-Type": "application/json"}
        if token is not None:
            headers["X-Api-Token"] = token
        request = urllib.request.Request(self.url, json.dumps(payload).encode(), headers)
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                return response.status, json.load(response)
        except urllib.error.HTTPError as error:
            return error.code, json.load(error)

    def stop(self):
        self.server.terminate()
        self.server.wait(TIMEOUT)


def instant(text):
    """The naive UTC value the database returns for a contract time."""
    return datetime.fromisoformat(text).astimezone(UTC).replace(tzinfo=None)
