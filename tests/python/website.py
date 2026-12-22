"""The website under test: a copy of web/ behind `php -S`, with the test database."""

import json
import shutil
import socket
import subprocess
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import pymysql

ROOT = Path(__file__).parents[2]
# Matches docker-compose.yml.
DATABASE = {"host": "127.0.0.1", "port": 33060, "user": "csolar", "password": "csolar-test"}
NAME = "csolar_test"
TABLES = ("live_house", "live_car", "buckets", "days")
TIMEOUT = 10


def connect():
    return pymysql.connect(
        **DATABASE, database=NAME, autocommit=True, connect_timeout=TIMEOUT, read_timeout=TIMEOUT
    )


def reset_tables(connection):
    schema = (ROOT / "web/sql/01_measurements.sql").read_text()
    with connection.cursor() as cursor:
        cursor.execute(f"DROP TABLE IF EXISTS {', '.join(TABLES)}")
        for statement in filter(str.strip, schema.split(";")):
            cursor.execute(statement)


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


class Website:
    def __init__(self, directory):
        self.web = directory / "web"
        # The developer's config.php stays where it is.
        shutil.copytree(ROOT / "web", self.web, ignore=shutil.ignore_patterns("config.php"))
        port = free_port()
        self.url = f"http://127.0.0.1:{port}/api/ingest.php"
        command = ["php", "-S", f"127.0.0.1:{port}", "-t", str(self.web / "public")]
        with (directory / "server.log").open("w") as log:
            self.server = subprocess.Popen(command, stdout=log, stderr=log)
        wait_for(port, self.server)

    def set_token(self, token):
        dsn = f"mysql:host={DATABASE['host']};port={DATABASE['port']};dbname={NAME};charset=utf8mb4"
        values = {"db_dsn": dsn, "db_user": DATABASE["user"], "api_token": token}
        values["db_password"] = DATABASE["password"]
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
