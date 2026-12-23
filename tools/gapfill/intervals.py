"""The 5-minute intervals. Per field the inverter's log wins over the hourly mean filling 12 of
them, and Home Assistant's 5-minute mean wins over both."""

from collector.domain.buckets import INTERVAL_SECONDS
from collector.domain.house import MEASURED
from collector.domain.values import PERCENT, total
from tools.gapfill.dump import PERIODS, readings, starts

SENSORS = [sensor for sensors, _ in MEASURED.values() for sensor in sensors]
# Seconds per row of each source. Later entries win.
SPANS = {"hour": PERIODS["hour"], "log": INTERVAL_SECONDS, "5minute": PERIODS["5minute"]}


def intervals(series, first, end):
    """{start: {field: (value, period)}} for the intervals from `first` to before `end`."""
    found = {}
    for period in SPANS:
        for start, values in _means(series.get(period, {})):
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
    for at in range(start, start + SPANS[period], INTERVAL_SECONDS):
        if at in wanted and tagged:
            _merge(found.setdefault(at, {}), tagged)


def _merge(known, finer):
    """A negative logged consumption does not replace a coarser value, as it would be left out."""
    value, period = finer.get("consumption", (0, None))
    if period == "log" and value < 0 and "consumption" in known:
        finer = {field: entry for field, entry in finer.items() if field != "consumption"}
    known.update(finer)
