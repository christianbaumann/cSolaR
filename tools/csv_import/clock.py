"""Berlin wall clock times of one file, in file order, as UTC."""

from datetime import UTC
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
INTERVAL_MINUTES = 5


def _utc(local, fold):
    return local.replace(tzinfo=BERLIN, fold=fold).astimezone(UTC)


def _repeated(local):
    """Whether the autumn change shows this time twice."""
    return _utc(local, 0) < _utc(local, 1)


def _jumped_back(previous, local):
    return local < previous and local.date() == previous.date() and _repeated(previous)


class Clock:
    """Rows of the repeated hour belong to its second pass once the time has jumped back."""

    def __init__(self):
        self._previous = None
        self._fold = 0

    def utc(self, local):
        """Raises ValueError for a time that did not exist or starts no interval."""
        if _utc(local, 0).astimezone(BERLIN).replace(tzinfo=None) != local:
            raise ValueError("this time does not exist in Berlin")
        if local.minute % INTERVAL_MINUTES:
            raise ValueError("not the start of a 5-minute interval")
        self._follow(local)
        return f"{_utc(local, self._fold):%Y-%m-%dT%H:%M:%SZ}"

    def _follow(self, local):
        previous, self._previous = self._previous, local
        if not _repeated(local):
            self._fold = 0
        elif previous and _jumped_back(previous, local):
            self._fold = 1
