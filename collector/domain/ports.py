"""What the 5-minute history needs from outside."""

from dataclasses import dataclass
from datetime import date
from typing import Protocol


@dataclass(frozen=True)
class OpenDay:
    """A date without a final value yet."""

    date: date
    # The largest counters read that evening.
    counters: dict
    # The names of those that were also read late enough to be final.
    late: frozenset


class Buffer(Protocol):
    """Survives restarts. Every method raises BufferFailed."""

    def add_sample(self, start, values): ...

    def closed_samples(self, before):
        """{interval start: [values]} of the intervals that started earlier."""

    def seal(self, start, row):
        """Replaces the samples of an interval by the row to send."""

    def open_day(self, date): ...

    def last_day(self):
        """The date opened last, or None."""

    def keep_counters(self, date, counters, late):
        """Keeps the largest of each: within a day a counter only rises, until its reset."""

    def open_days(self):
        """[OpenDay], oldest first."""

    def finish_day(self, date, row): ...

    def waiting(self, part, limit):
        """[(key, row)] to send, oldest first; refused rows are left out."""

    def delivered(self, part, keys): ...

    def refuse(self, part, key): ...


class Recorder(Protocol):
    def day_history(self, start, end):
        """{day sensor: [Reading]} in the order of recording. Raises Unavailable."""
