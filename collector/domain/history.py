"""Keeps what was measured until the website has stored it."""

from collector.domain.buckets import average, interval_start
from collector.domain.house import MEASURED


class History:
    def __init__(self, buffer, days, backlog):
        self._buffer, self._days, self._backlog = buffer, days, backlog

    def record(self, now, values, readings):
        """`values` are the payload fields of this reading, `readings` the sensors."""
        start = interval_start(now)
        measured = {field: values[field] for field in MEASURED if field in values}
        if measured:
            self._buffer.add_sample(start, measured)
        self._seal(start)
        self._days.note(now, readings)
        self._days.finish(now, bool(readings))

    def send(self):
        self._backlog.send()

    def _seal(self, running):
        for start, samples in self._buffer.closed_samples(running).items():
            self._buffer.seal(start, {"time": start, **average(samples)})
