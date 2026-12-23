"""The ingest endpoint of the website."""

import json

from collector.adapters.http import HttpFailed, fetch_json
from collector.domain.errors import DeliveryFailed

STORED = {"status": "ok"}


class Website:
    def __init__(self, url, token):
        self._url = url
        self._headers = {"Content-Type": "application/json", "X-Api-Token": token}

    def deliver(self, payload):
        try:
            reply = fetch_json(self._url, self._headers, json.dumps(payload).encode())
        except HttpFailed as error:
            raise DeliveryFailed(str(error), error.status, error.unreachable) from None
        if reply != STORED:
            raise DeliveryFailed("unexpected reply")
