"""The 5-minute intervals. A 5-minute mean wins over the hourly one filling its 12 intervals."""

from collector.domain.buckets import INTERVAL_SECONDS
from collector.domain.house import MEASURED
from collector.domain.values import PERCENT, total
from tools.gapfill.dump import PERIODS, readings, starts

SENSORS = [sensor for sensors, _ in MEASURED.values() for sensor in sensors]


def intervals(series, first, end):
    """{start: {field: (value, period)}} for the intervals from `first` to before `end`."""
    found = {}
    for period in PERIODS:
        for start, values in _means(series[period]):
            _fill(found, (start, period), values, range(first, end))
    return found


def _means(rows):
    for start in starts(SENSORS, rows):
        yield start, _fields(rows, start)


def _fields(rows, start):
    values = {}
    for field, (sensors, quantity) in MEASURED.items():
        unit = "%" if quantity is PERCENT else "W"
        value = total(readings(sensors, rows, start, ("mean", unit)), sensors, quantity)
        if value is not None:
            values[field] = value
    return values


def _fill(found, row, values, wanted):
    start, period = row
    tagged = {field: (value, period) for field, value in values.items()}
    for at in range(start, start + PERIODS[period], INTERVAL_SECONDS):
        if at in wanted and tagged:
            found.setdefault(at, {}).update(tagged)
