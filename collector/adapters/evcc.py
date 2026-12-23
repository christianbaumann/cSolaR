"""The charge point, from evcc's /api/state."""

from collector.adapters.http import HttpFailed, fetch_json
from collector.domain.car import Loadpoint
from collector.domain.errors import Unavailable

KEYS = {
    "connected": "connected",
    "charging": "charging",
    "power": "chargePower",
    "soc": "vehicleSoc",
    "title": "vehicleTitle",
}
# Missing while evcc has not read them from the charger; evcc then shows no car.
WHEN_MISSING = {"connected": False, "charging": False}


class Evcc:
    name = "evcc"

    def __init__(self, url, loadpoint=None):
        self._url = f"{url.rstrip('/')}/api/state"
        self._title = loadpoint

    def read(self):
        found = self._matching(self._loadpoints())
        if len(found) != 1:
            raise Unavailable("no matching loadpoint")
        state = WHEN_MISSING | found[0]
        return Loadpoint(**{field: state.get(key) for field, key in KEYS.items()})

    def _matching(self, loadpoints):
        if self._title is None:
            return loadpoints
        return [item for item in loadpoints if item.get("title") == self._title]

    def _loadpoints(self):
        try:
            reply = fetch_json(self._url)
            # Older evcc versions wrap the state in "result".
            loadpoints = reply.get("result", reply)["loadpoints"]
        except HttpFailed as error:
            raise Unavailable(str(error)) from None
        except (AttributeError, KeyError, TypeError):
            raise Unavailable("unexpected reply") from None
        if not isinstance(loadpoints, list) or not all(isinstance(i, dict) for i in loadpoints):
            raise Unavailable("unexpected reply")
        return loadpoints
