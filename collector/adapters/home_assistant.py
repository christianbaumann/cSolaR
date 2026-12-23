"""The inverter's sensors, as the RCT Power integration publishes them in Home Assistant."""

from dataclasses import replace
from datetime import datetime
from urllib.parse import quote, urlencode

from collector.adapters.http import HttpFailed, fetch_json
from collector.domain.counters import DAY_SENSORS
from collector.domain.errors import Unavailable
from collector.domain.values import Reading


class HomeAssistant:
    name = "Home Assistant"

    def __init__(self, settings, health):
        self._api = f"{settings.home_assistant_url.rstrip('/')}/api"
        self._headers = {"Authorization": f"Bearer {settings.home_assistant_token}"}
        self._entities, self._health = settings.entities, health

    def read(self):
        states = self._states()
        readings = {}
        for sensor, entity in self._entities.items():
            if entity in states:
                self._health.ok(entity)
                readings[sensor] = states[entity]
            else:
                self._health.failed(entity, "not found in Home Assistant")
        return readings

    def day_history(self, start, end):
        sensors = {self._entities[sensor]: sensor for sensor in DAY_SENSORS}
        query = urlencode({"filter_entity_id": ",".join(sensors), "end_time": end.isoformat()})
        path = f"history/period/{quote(start.isoformat())}?{query}"
        return self._ask(path, lambda reply: _series(reply, sensors))

    def _states(self):
        return self._ask("states", _by_entity)

    def _ask(self, path, parse):
        try:
            return parse(fetch_json(f"{self._api}/{path}", self._headers))
        except HttpFailed as error:
            raise Unavailable(str(error)) from None
        except (AttributeError, KeyError, IndexError, TypeError, ValueError):
            raise Unavailable("unexpected reply") from None


def _reading(item):
    return Reading(item["state"], item["attributes"].get("unit_of_measurement"))


def _by_entity(reply):
    return {item["entity_id"]: _reading(item) for item in reply}


def _series(reply, sensors):
    """One list of states per entity; only its first item surely names it."""
    series = (items for items in reply if items)
    return {sensors[items[0]["entity_id"]]: [_recorded(item) for item in items] for items in series}


def _recorded(item):
    at = datetime.fromisoformat(item["last_updated"])
    return replace(_reading(item), at=at)
