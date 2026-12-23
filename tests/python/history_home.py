"""A collector with a settable clock on the fake home, restartable on the same buffer."""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from jsonschema import Draft202012Validator

from collector.main import build
from tests.python.fake_home import Home

SCHEMA = json.loads((Path(__file__).parents[2] / "contract/ingest.schema.json").read_text())
BERLIN = ZoneInfo("Europe/Berlin")
DAY_SENSORS = (
    "generator_a_energy_production_day",
    "generator_b_energy_production_day",
    "grid_energy_production_day",
    "consumer_energy_consumption_day",
    "grid_energy_consumption_day",
    "external_energy_production_day",
)


def utc(clock, date="2026-06-01"):
    return datetime.fromisoformat(f"{date}T{clock}:00").replace(tzinfo=UTC)


def local(clock, date="2026-06-01"):
    return datetime.fromisoformat(f"{date}T{clock}:00").replace(tzinfo=BERLIN).astimezone(UTC)


def stamp(time):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ")


class History:
    def __init__(self, directory):
        self.home, self.directory, self.now = Home(), directory, utc("09:00")
        self.collector = None

    def read_at(self, time):
        self.now = time
        if self.collector is None:
            path = self.directory / "config.toml"
            path.write_text(self.home.config())
            self.collector = build(path, lambda: self.now)
        self.collector.take_reading()

    def restart(self):
        self.collector = None

    def read_every_5_minutes(self, start, end):
        """One reading a minute into each interval that starts in [start, end)."""
        while start < end:
            self.read_at(start + timedelta(minutes=1))
            start += timedelta(minutes=5)

    def solar_counters(self, a, b):
        self.home.report(DAY_SENSORS[0], str(a))
        self.home.report(DAY_SENSORS[1], str(b))

    def rows(self, part):
        """Every row of this part that the website stored, in the order of arrival."""
        return [row for body in self.home.website.accepted for row in body.get(part, [])]

    def bucket(self, clock):
        [row] = [row for row in self.rows("buckets") if row["time"] == stamp(utc(clock))]
        return row

    def stop(self):
        self.home.stop()
        for payload in self.home.received():
            Draft202012Validator(SCHEMA).validate(payload)
