"""Statistics dumps as saved from Home Assistant, built for the tests of the gap fill."""

import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
PREFIX = "sensor.rct_power_storage_"
POWERS = (
    "all_generators_power",
    "external_generator_s0_power",
    "inverter_ac_power",
    "consumer_power",
    "grid_power",
    "battery_power",
    "battery_state_of_charge",
)
TOTALS = (
    "all_generators_energy_production_total",
    "external_energy_production_total",
    "grid_energy_production_absolute_total",
    "consumer_energy_consumption_total",
    "grid_energy_consumption_total",
)
DAY = "2026-11-03"


def at(clock, day=DAY):
    return datetime.fromisoformat(f"{day}T{clock}").replace(tzinfo=BERLIN)


def _milliseconds(instant):
    return int(instant.timestamp()) * 1000


class Dump:
    def __init__(self):
        self.data = {"hour": {}, "5minute": {}}

    def row(self, sensor, start, values):
        self._add("hour", sensor, {"start": _milliseconds(start), **values})

    def _add(self, period, sensor, row):
        self.data[period].setdefault(PREFIX + sensor, []).append(row)

    def mean(self, sensor, clock, value):
        self.row(sensor, at(clock), {"mean": value})

    def fine_mean(self, sensor, clock, value):
        self._add("5minute", sensor, {"start": _milliseconds(at(clock)), "mean": value})

    def hours(self, day=DAY, skip=()):
        """A whole day of hourly means, and counters from the hour before it on."""
        start = at("00:00", day)
        end = at("00:00", str(start.date() + timedelta(1)))
        for number in range(-1, int((end.timestamp() - start.timestamp()) // 3600)):
            self._hour(datetime.fromtimestamp(start.timestamp() + 3600 * number, BERLIN), skip)

    def _hour(self, start, skip):
        if start.hour in skip:
            return
        for sensor in POWERS:
            self.row(sensor, start, {"mean": 0})
        for sensor in TOTALS:
            self.row(sensor, start, {"state": 1000})

    def counter(self, sensor, clock, wh):
        """Sets the counter of the hourly row from `clock` on, up to the next call."""
        since = _milliseconds(at(clock))
        for row in self.data["hour"][PREFIX + sensor]:
            if row["start"] >= since:
                row["state"] = wh

    def save(self, folder):
        path = folder / "dump.json"
        path.write_text(json.dumps(self.data))
        return path
