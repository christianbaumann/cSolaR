"""Averages of the 5-minute intervals, keyed by their start in UTC."""

from datetime import UTC, datetime

from collector.domain.values import DECIMALS

INTERVAL_SECONDS = 300
TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def interval_start(time):
    seconds = int(time.timestamp())
    return datetime.fromtimestamp(seconds - seconds % INTERVAL_SECONDS, UTC).strftime(TIME_FORMAT)


def average(samples):
    """A field missing in a sample does not count towards its mean."""
    fields = dict.fromkeys(field for sample in samples for field in sample)
    return {field: _mean(samples, field) for field in fields}


def _mean(samples, field):
    values = [sample[field] for sample in samples if field in sample]
    return round(sum(values) / len(values), DECIMALS)
