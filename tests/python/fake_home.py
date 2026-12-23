"""Home Assistant, evcc and the website as small HTTP servers on this machine."""

import json
import threading
from datetime import UTC, datetime, time, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
FIXTURES = Path(__file__).parent / "fixtures"
OK = {"status": "ok"}
PREFIX = "sensor.rct_power_storage_"
SETTINGS = """
[website]
url = "{website}/api/ingest.php"
token = "website-secret"
[home_assistant]
url = "{ha}"
token = "ha-secret"
[home_assistant.entities]
{entities}
[evcc]
url = "{evcc}"
{evcc_extra}
"""


def _window_start(path):
    return datetime.fromisoformat(unquote(path.split("?")[0].rsplit("/", 1)[1]))


def _change(start, hour, change):
    if not isinstance(change, tuple):
        return start + timedelta(hours=hour), change
    clock, state = change
    day = start.astimezone(BERLIN).date()
    at = datetime.combine(day, time.fromisoformat(clock), BERLIN)
    return at.astimezone(UTC), state


def _items(start, before, changes):
    items = [] if before is None else [(start, before)]
    return items + [_change(start, hour, change) for hour, change in enumerate(changes or [], 1)]


def fixture(name):
    return json.loads((FIXTURES / name).read_text())


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.answer()

    def do_POST(self):
        self.answer()

    def answer(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        fake = self.server.fake
        fake.requests.append((self.command, self.path, dict(self.headers), body))
        if fake.down:
            self.close_connection = True
            return
        status, reply = fake.judge(self.path, body) or (fake.status, fake.body)
        if status == 200 and self.command == "POST" and reply == OK:
            fake.accepted.append(json.loads(body))
        self.reply(status, fake.headers, json.dumps(reply).encode())

    def reply(self, status, headers, data):
        self.send_response(status)
        for name, value in {**headers, "Content-Length": str(len(data))}.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


class Fake:
    """Answers every request with `body`, or drops the connection while `down`."""

    def __init__(self, body):
        self.body, self.status, self.headers, self.down = body, 200, {}, False
        self.requests, self.accepted = [], []
        self.judge = lambda path, body: None
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.fake = self
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, args=(0.01,), daemon=True).start()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()


class Home:
    def __init__(self):
        self.ha = Fake(fixture("ha_states.json"))
        self.evcc = Fake(fixture("evcc_state.json"))
        self.website = Fake(OK)

    def history(self, days, before=None):
        """Serves /api/history/period like Home Assistant, or a status to fail with.

        `days` maps an entity slug to its changes within the window: a state, an hour apart,
        or (local clock, state). `before` maps a slug to the last state known before the window,
        however old; Home Assistant returns it first, stamped with the window start.
        """

        def judge(path, body):
            if not path.startswith("/api/history/"):
                return None
            if isinstance(days, int):
                return days, {}
            start = _window_start(path)
            older = before or {}
            slugs = {**older, **days}
            return 200, [
                self._series(slug, _items(start, older.get(slug), days.get(slug))) for slug in slugs
            ]

        self.ha.judge = judge

    def _series(self, slug, items):
        sensor = next(s for s in self.ha.body if s["entity_id"] == PREFIX + slug)
        return [
            {**sensor, "state": str(state), "last_updated": at.isoformat()} for at, state in items
        ]

    def report(self, slug, state):
        next(s for s in self.ha.body if s["entity_id"] == PREFIX + slug)["state"] = state

    def loadpoint(self, **values):
        self.evcc.body["loadpoints"][0].update(values)

    def leave_out(self, *keys):
        for key in keys:
            del self.evcc.body["loadpoints"][0][key]

    def received(self):
        """The bodies of the deliveries the website got and answered."""
        return [json.loads(request[3]) for request in self.website.requests]

    def config(self, evcc="", entities=""):
        urls = {"website": self.website.url, "ha": self.ha.url, "evcc": self.evcc.url}
        return SETTINGS.format(**urls, evcc_extra=evcc, entities=entities)

    def stop(self):
        for fake in (self.ha, self.evcc, self.website):
            fake.stop()
