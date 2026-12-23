"""One value set per interval and per day, and what was found on the way."""

from dataclasses import dataclass
from datetime import timedelta


@dataclass(frozen=True)
class Merged:
    buckets: list
    days: list
    rows: int
    duplicates: int
    conflicts: int
    day_conflicts: int
    power_days: int
    missing_days: list


def merge(entries):
    buckets = _group(entries, "buckets")
    days = _group(entries, "days")
    power_days = {entry.day for rows in buckets.values() for entry in rows}
    return Merged(
        buckets=_winners(buckets, "time"),
        days=_winners(days, "date"),
        **_findings(entries, buckets, days),
        power_days=len(power_days),
        missing_days=_gaps(power_days),
    )


def _findings(entries, buckets, days):
    return {
        "rows": len(entries),
        "duplicates": len(entries) - len(buckets) - len(days),
        "conflicts": _conflicts(buckets),
        "day_conflicts": _conflicts(days),
    }


def _group(entries, part):
    """The rows of each key, the winner last."""
    groups = {}
    for entry in sorted(entries, key=lambda entry: entry.rank):
        if entry.part == part:
            groups.setdefault(entry.key, []).append(entry)
    return groups


def _winners(groups, key_name):
    return [{key_name: key, **groups[key][-1].values} for key in sorted(groups)]


def _conflicts(groups):
    return sum(any(row.values != rows[0].values for row in rows) for rows in groups.values())


def _gaps(days):
    if not days:
        return []
    first = min(days)
    span = (first + timedelta(offset) for offset in range((max(days) - first).days))
    return [day for day in span if day not in days]
