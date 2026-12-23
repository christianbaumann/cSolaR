"""The inverter's sensors, as the RCT Power integration publishes them in Home Assistant."""

from collector.adapters.http import HttpFailed, fetch_json
from collector.domain.errors import Unavailable
from collector.domain.values import Reading


class HomeAssistant:
    name = "Home Assistant"

    def __init__(self, settings, health):
        self._url = f"{settings.home_assistant_url.rstrip('/')}/api/states"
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

    def _states(self):
        try:
            reply = fetch_json(self._url, self._headers)
            return {item["entity_id"]: _reading(item) for item in reply}
        except HttpFailed as error:
            raise Unavailable(str(error)) from None
        except (AttributeError, KeyError, TypeError):
            raise Unavailable("unexpected reply") from None


def _reading(item):
    return Reading(item["state"], item["attributes"].get("unit_of_measurement"))
