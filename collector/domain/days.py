"""Which local dates still need their final daily energy, and where it comes from.

A day's value is the largest counter read from 21:00 on, as an inverter clock running ahead resets
them early. It is final if every counter was also read from 23:50 on; else Home Assistant's
history is asked too. Counters read shortly after midnight may still be yesterday's,
so nothing is finished before 00:10.
"""

from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

from collector.domain.counters import COUNTERS, day_peaks, day_values
from collector.domain.errors import Unavailable
from collector.domain.health import LOG

BERLIN = ZoneInfo("Europe/Berlin")
COUNTING_FROM = time(21)
LAST_READING = time(23, 50)
SETTLED = time(0, 10)
# Home Assistant's recorder keeps about this many days.
RECORDER_DAYS = timedelta(days=10)
ONE_DAY = timedelta(days=1)
HISTORY = "Home Assistant history"


class DayBook:
    def __init__(self, buffer, recorder, health):
        self._buffer, self._recorder, self._health = buffer, recorder, health

    def note(self, now, readings):
        local = now.astimezone(BERLIN)
        self._open_until(local.date())
        counters = day_values(readings) if local.time() >= COUNTING_FROM else {}
        if counters:
            late = local.time() >= LAST_READING
            self._buffer.keep_counters(local.date(), counters, late)

    def finish(self, now, reachable):
        """`reachable`: whether Home Assistant answered this time, so its history may."""
        local = now.astimezone(BERLIN)
        today = local.date()
        until = today if local.time() >= SETTLED else today - ONE_DAY
        for day in self._buffer.open_days():
            if day.date < until and (reachable or not _needs_history(day, today)):
                self._finish_one(day, today)

    def _finish_one(self, day, today):
        try:
            self._finish(day.date, self._values(day, today))
        except Unavailable as error:
            self._health.failed(HISTORY, error)

    def _open_until(self, today):
        """Opens today and every date since the last run."""
        last = self._buffer.last_day()
        first = today if last is None or last >= today else last + ONE_DAY
        oldest = today - RECORDER_DAYS
        if first < oldest:
            _give_up(f"{first} to {oldest - ONE_DAY}")
            first = oldest
        for offset in range((today - first).days + 1):
            self._buffer.open_day(first + offset * ONE_DAY)

    def _finish(self, date, values):
        """`values` None gives the date up; empty keeps it for a later try."""
        if values is None:
            self._buffer.finish_day(date, None)
        elif values:
            self._buffer.finish_day(date, {"date": date.isoformat(), **values})

    def _values(self, day, today):
        if _needs_history(day, today):
            return self._completed(day)
        if day.late:
            return day.counters
        _give_up(day.date)
        return None

    def _completed(self, day):
        recorded = self._recorded(day.date)
        if not recorded and not day.late:
            return {}
        both = recorded | day.counters
        return {name: max(value, recorded.get(name, value)) for name, value in both.items()}

    def _recorded(self, date):
        start, end = _window(date)
        readings = self._recorder.day_history(start, end)
        self._health.ok(HISTORY)
        evening = datetime.combine(date, COUNTING_FROM, BERLIN)
        return day_values(day_peaks(readings, start, evening))


def _needs_history(day, today):
    return len(day.late) < len(COUNTERS) and today - day.date <= RECORDER_DAYS


def _give_up(dates):
    LOG.warning("no day values for %s: older than Home Assistant keeps", dates)


def _window(date):
    start = datetime.combine(date, SETTLED, BERLIN)
    end = datetime.combine(date + ONE_DAY, time(), BERLIN)
    return start.astimezone(UTC), end.astimezone(UTC)
