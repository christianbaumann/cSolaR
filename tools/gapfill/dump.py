"""Saved Home Assistant statistics: {"hour": {entity: [row]}, "5minute": {entity: [row]}}.

`start` is the start of the row's period in ms since 1970. `mean` is the average over the period,
`state` the counter at its end. The rows name no unit; Home Assistant has power in W, the battery
charge level in % and energy in Wh.
"""

import json
import operator

from collector.adapters.config import ENTITY_PREFIX
from collector.domain.values import Reading
from tools.gapfill.errors import UnreadableDump

# Seconds per row. Later entries are the finer ones and win.
PERIODS = {"hour": 3600, "5minute": 300}


def load(paths):
    """{period: {sensor: {start in seconds: row}}}; of two dumps the later one wins."""
    series = {period: {} for period in PERIODS}
    for path in paths:
        for period, entities in _read(path).items():
            _add(series[period], entities)
    return series


def readings(sensors, rows, start, column):
    """The `column`, as (key, unit), of the rows at `start`, as the collector reads sensors."""
    key, unit = column
    found = {sensor: rows.get(sensor, {}).get(start) for sensor in sensors}
    return {sensor: Reading(row and row[key], unit) for sensor, row in found.items()}


def starts(sensors, rows):
    return sorted({start for sensor in sensors for start in rows.get(sensor, {})})


def _read(path):
    try:
        data = json.loads(path.read_text())
        return {period: _rows(data[period]) for period in PERIODS}
    except (ValueError, KeyError, TypeError, AttributeError):
        raise UnreadableDump(f"{path}: not a statistics dump") from None


def _rows(entities):
    return {
        entity.removeprefix(ENTITY_PREFIX): {_seconds(row): _checked(row) for row in rows}
        for entity, rows in entities.items()
    }


def _seconds(row):
    # Raises TypeError for anything but a whole number.
    return operator.index(row["start"]) // 1000


def _checked(row):
    return {"mean": row.get("mean"), "state": row.get("state")}


def _add(series, entities):
    for sensor, rows in entities.items():
        series.setdefault(sensor, {}).update(rows)
