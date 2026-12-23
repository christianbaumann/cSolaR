"""Daily energy: what the total counters rose between two Berlin midnights.

The day counters are not used, as they can carry the previous day over.
"""

from collector.domain.house import TOTALS
from collector.domain.values import total
from tools.gapfill.dump import PERIODS, readings, starts

# Counters jitter by some Wh; a larger step down means the day's difference is wrong.
MAX_FALL_KWH = 0.1
NO_EDGE = "no counter at the day's start or end"
FELL = "counter fell"
# A lifetime total read as 0 would count in full as that day's energy.
ZERO = "counter read 0"


def counters(series):
    """{field: (sum, parts)}: {instant: kWh} of the field's counters together and of each."""
    return {field: _counted(series, *source) for field, source in TOTALS.items()}


def day_values(counted, first, last):
    """The fields of the day from `first` to `last`, and why the others are unknown."""
    values, unknown = {}, {}
    for field, (series, parts) in counted.items():
        reason = _doubt(series, parts, (first, last))
        if reason:
            unknown[field] = reason
        else:
            values[field] = round(series[last] - series[first], 3)
    return values, unknown


def _doubt(series, parts, day):
    first, last = day
    if first not in series or last not in series:
        return NO_EDGE
    if any(part[first] == 0 and part[last] > MAX_FALL_KWH for part in parts):
        return ZERO
    return FELL if _fell(series, first, last) else None


def _counted(series, sensors, quantity):
    parts = [_series(series, (sensor,), quantity) for sensor in sensors]
    return _series(series, sensors, quantity), parts


def _series(series, sensors, quantity):
    found = {}
    for period, seconds in PERIODS.items():
        for start in starts(sensors, series[period]):
            read = readings(sensors, series[period], start, ("state", "Wh"))
            found[start + seconds] = total(read, sensors, quantity)
    return {at: value for at, value in found.items() if value is not None}


def _fell(series, first, last):
    steps = [series[at] for at in sorted(series) if first <= at <= last]
    drops = any(low - high < -MAX_FALL_KWH for high, low in zip(steps, steps[1:], strict=False))
    return drops or series[last] < series[first]
