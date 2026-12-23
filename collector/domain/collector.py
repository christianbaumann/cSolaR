"""One reading: ask both sources, send what they answered, then keep and send the history."""

from dataclasses import dataclass, field
from functools import partial
from typing import Protocol

from collector.domain.buckets import TIME_FORMAT
from collector.domain.car import CarSettings, car_values
from collector.domain.errors import BufferFailed, DeliveryFailed, Unavailable
from collector.domain.health import Health
from collector.domain.history import History
from collector.domain.house import house_values


class Source(Protocol):
    name: str

    def read(self):
        """Raises Unavailable."""


class Website(Protocol):
    def deliver(self, payload):
        """Raises DeliveryFailed."""


@dataclass
class Collector:
    house: Source
    car: Source
    website: Website
    now: object
    history: History
    car_settings: CarSettings = CarSettings()
    health: Health = field(default_factory=Health)

    def take_reading(self):
        now = self.now()
        readings = self._ask(self.house) or {}
        house = house_values(readings, self.health) if readings else {}
        online = self._send_live(now, house)
        self._keep(partial(self.history.record, now, house, readings), online)

    def _send_live(self, now, house):
        car = self._car_values()
        values = {**house, "car": car} if car else house
        if not values:
            return True
        return self._deliver({"live": {"time": now.strftime(TIME_FORMAT), **values}})

    def _keep(self, record, online):
        try:
            record()
            # Without the website the backlog would only cost another time limit.
            if online:
                self.history.send()
        except BufferFailed as error:
            self.health.failed("buffer", error)
            return
        self.health.ok("buffer")

    def _car_values(self):
        loadpoint = self._ask(self.car)
        return {} if loadpoint is None else car_values(loadpoint, self.car_settings)

    def _ask(self, source):
        try:
            answer = source.read()
        except Unavailable as error:
            self.health.failed(source.name, error)
            return None
        self.health.ok(source.name)
        return answer

    def _deliver(self, payload):
        """False if the website cannot be reached."""
        # A live snapshot that does not arrive is dropped: the next one replaces it.
        try:
            self.website.deliver(payload)
        except DeliveryFailed as error:
            self.health.failed("website", error)
            return not error.unreachable
        self.health.ok("website")
        return True
