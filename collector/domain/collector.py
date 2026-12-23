"""One reading: ask both sources and send what they answered, once."""

from dataclasses import dataclass, field
from typing import Protocol

from collector.domain.car import CarSettings, car_values
from collector.domain.errors import DeliveryFailed, Unavailable
from collector.domain.health import Health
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
    car_settings: CarSettings = CarSettings()
    health: Health = field(default_factory=Health)

    def take_reading(self):
        time = self.now().strftime("%Y-%m-%dT%H:%M:%SZ")
        values = self._house_values()
        car = self._car_values()
        if car:
            values["car"] = car
        if values:
            self._deliver({"live": {"time": time, **values}})

    def _house_values(self):
        readings = self._ask(self.house)
        return {} if readings is None else house_values(readings, self.health)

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
        # A live snapshot that does not arrive is dropped: the next one replaces it.
        try:
            self.website.deliver(payload)
        except DeliveryFailed as error:
            self.health.failed("website", error)
            return
        self.health.ok("website")
