"""Statistics of the gap to `buckets` and `days`, and what is known about each Berlin day."""

from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta

from collector.domain.buckets import TIME_FORMAT
from tools.csv_import.clock import BERLIN
from tools.gapfill.counters import counters, day_values
from tools.gapfill.dump import PERIODS
from tools.gapfill.intervals import intervals


@dataclass(frozen=True)
class Day:
    date: date
    # Its intervals: {start: {field: (value, period)}}.
    intervals: dict
    values: dict
    # Field: why it has no daily value. Empty for a day that is not over.
    unknown: dict
    over: bool
    # Seconds from midnight to midnight, or to where the gap ends.
    length: int
    # Intervals whose consumption was negative and is left out.
    negative: int


@dataclass(frozen=True)
class Gap:
    buckets: list
    days: list
    report: list


def convert(series, first, end):
    """The days from the date `first` to before the instant `end`."""
    found = intervals(series, midnight(first), end)
    known = (series, found, counters(series), min(end, _data_end(series)))
    days = [_day(known, day, end) for day in _dates(first, end)]
    return Gap(_buckets(days), _entries(days), days)


def midnight(day):
    return int(datetime.combine(day, time(), BERLIN).timestamp())


def _dates(first, end):
    last = datetime.fromtimestamp(end - 1, BERLIN).date()
    return [first + timedelta(offset) for offset in range((last - first).days + 1)]


def _data_end(series):
    ends = [
        max(rows) + seconds
        for period, seconds in PERIODS.items()
        for rows in series[period].values()
        if rows
    ]
    return max(ends, default=0)


def _day(known, day, end):
    _, found, counted, data_end = known
    first, last = midnight(day), midnight(day + timedelta(1))
    over = last <= data_end
    values, unknown = day_values(counted, first, last) if over else ({}, {})
    own = {at: dict(found[at]) for at in range(first, last, 300) if at in found}
    negative = _drop_negative(own)
    return Day(day, own, values, unknown, over, min(last, end) - first, negative)


def _drop_negative(own):
    """The consumption cannot be negative, so such a sum is unknown."""
    wrong = [fields for fields in own.values() if fields.get("consumption", (0,))[0] < 0]
    for fields in wrong:
        del fields["consumption"]
    return len(wrong)


def _buckets(days):
    return [
        {"time": _utc(at), **{field: value for field, (value, _) in fields.items()}}
        for day in days
        for at, fields in sorted(day.intervals.items())
        if fields
    ]


def _entries(days):
    return [{"date": day.date.isoformat(), **day.values} for day in days if day.values]


def _utc(at):
    return datetime.fromtimestamp(at, UTC).strftime(TIME_FORMAT)
