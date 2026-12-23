"""One line per day: where its values come from and what is missing. No measured values."""

from collector.domain.house import MEASURED

# Sources of a day's intervals: what they are called. Any other combination is mixed.
RESOLUTIONS = {(): "no intervals", ("5minute",): "5-minute", ("hour",): "hourly", ("log",): "log"}
# Daily field: the interval field the website derives it from.
DERIVED_FROM = {
    "pv_kwh": "pv",
    "feed_in_kwh": "grid",
    "consumption_kwh": "consumption",
    "grid_draw_kwh": "grid",
}


def lines(days):
    empty = [str(day.date) for day in days if not day.intervals and not day.values]
    listed = [_line(day) for day in days if str(day.date) not in empty]
    return [*listed, f"days with no data: {len(empty)} {', '.join(empty)}".rstrip()]


def _line(day):
    parts = [_coverage(day), *_missing(day), *_daily(day)]
    return f"{day.date}: {'; '.join(parts)}"


def _coverage(day):
    periods = {period for fields in day.intervals.values() for _, period in fields.values()}
    source = RESOLUTIONS.get(tuple(sorted(periods)), "mixed")
    hours = sum(bool(fields) for fields in day.intervals.values()) // 12
    return f"{source}, {hours} of {day.length // 3600} hours"


def _missing(day):
    short = [field for field in MEASURED if _count(day, field) < len(day.intervals)]
    if short:
        yield f"missing in intervals: {', '.join(short)}"
    if day.negative:
        yield f"negative consumption left out of {day.negative} intervals"


def _count(day, field):
    return sum(field in fields for fields in day.intervals.values())


def _daily(day):
    if not day.over:
        yield "day not over, no daily energy"
        return
    for field, reason in day.unknown.items():
        yield f"no daily {field} ({reason})"
    yield from _derived(day) if day.values else _all_derived(day)


def _derived(day):
    """What the website derives from the intervals of a day with some daily values."""
    derived = [field for field in day.unknown if _count(day, DERIVED_FROM[field])]
    if derived:
        yield f"{', '.join(derived)} {_means(day, derived)}"


def _all_derived(day):
    if not day.intervals:
        return
    yield "no daily energy, kWh derived from the intervals"
    doubtful = [field for field in ("feed_in_kwh", "grid_draw_kwh") if _hourly(day, field)]
    if doubtful:
        yield f"{', '.join(doubtful)} unreliable (hourly means)"


def _means(day, derived):
    if any(_hourly(day, field) for field in derived):
        return "derived from hourly means, unreliable"
    return "derived from 5-minute averages"


def _hourly(day, field):
    source = DERIVED_FROM[field]
    return any(fields.get(source, ("", ""))[1] == "hour" for fields in day.intervals.values())
