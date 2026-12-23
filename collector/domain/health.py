"""One log line when something fails or fails differently, and one when it works again."""

import logging

LOG = logging.getLogger("collector")


class Health:
    def __init__(self):
        self._failing = {}

    def failed(self, name, reason):
        if self._failing.get(name) != str(reason):
            self._failing[name] = str(reason)
            LOG.warning("%s: %s", name, reason)

    def ok(self, name):
        if name in self._failing:
            del self._failing[name]
            LOG.info("%s: working again", name)
