import pytest
from pytest_bdd import given, scenarios, then, when

from tests.python import csv_exports as exports
from tests.python.website import rows
from tools.csv_import.main import main

scenarios("../../features/csv_import_upload.feature")


@pytest.fixture
def folder(tmp_path):
    path = tmp_path / "csv"
    path.mkdir()
    return path


@given("a power export and a daily export")
def both_exports(folder):
    autumn = [exports.pv(f"26.10.2025 02:{minute:02}", 1) for minute in (50, 55, 0)]
    exports.power(folder, "Leistung-1.csv", *autumn)
    exports.daily(folder, "Energie-1.csv", ("26.10.2025", {"PV Erzeugung": "30.5"}))


@when("they are imported twice")
def imported_twice(folder, website, database, tmp_path):
    website.set_token("secret-token")
    config = tmp_path / "config.toml"
    config.write_text(f'[website]\nurl = "{website.url}"\ntoken = "secret-token"\n')
    for _ in range(2):
        assert main([str(folder), "--config", str(config)]) == 0


@then("the website will hold each interval and each day once")
def held_once(database):
    assert rows(database, "SELECT COUNT(*), SUM(pv) FROM buckets") == [(3, 3000)]
    assert rows(database, "SELECT COUNT(*), SUM(pv_kwh) FROM days") == [(1, 30.5)]
