"""Sends the finished intervals and days, oldest first, in limited batches."""

from collector.domain.errors import DeliveryFailed
from collector.domain.health import LOG

# Payload part: (most rows per batch, name in the log). One day of intervals, one month of days.
PARTS = {"buckets": (288, "interval"), "days": (31, "day")}
# The website will never store such a row: invalid, or too large.
REFUSALS = (400, 413)
NAME = "website history"
# Per cycle. Enough to isolate a row, few enough not to delay the readings if all are refused.
MAX_REQUESTS = 24


class Backlog:
    def __init__(self, buffer, website, health):
        self._buffer, self._website, self._health = buffer, website, health

    def send(self):
        self._requests_left = MAX_REQUESTS
        batch = self._waiting()
        if batch:
            self._try(batch)

    def _waiting(self):
        return [
            (part, key, row)
            for part, (limit, _) in PARTS.items()
            for key, row in self._buffer.waiting(part, limit)
        ]

    def _try(self, batch):
        try:
            self._send(batch)
        except DeliveryFailed as error:
            self._health.failed(NAME, error)
            return
        self._health.ok(NAME)

    def _send(self, batch):
        """Halves a refused batch until the row at fault is alone."""
        if not self._requests_left:
            return
        self._requests_left -= 1
        try:
            self._website.deliver(_payload(batch))
        except DeliveryFailed as error:
            self._narrow(batch, error)
        else:
            self._forget(batch)

    def _forget(self, batch):
        for part in PARTS:
            self._buffer.delivered(part, [key for name, key, _ in batch if name == part])

    def _narrow(self, batch, error):
        if error.status not in REFUSALS:
            raise error
        if len(batch) == 1:
            [(part, key, _)] = batch
            self._buffer.refuse(part, key)
            LOG.error("website: %s %s %s, kept in the buffer", PARTS[part][1], key, error)
            return
        half = len(batch) // 2
        self._send(batch[:half])
        self._send(batch[half:])


def _payload(batch):
    rows = {part: [row for name, _, row in batch if name == part] for part in PARTS}
    return {part: found for part, found in rows.items() if found}
