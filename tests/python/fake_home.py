"""Home Assistant, evcc and the website as small HTTP servers on this machine."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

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
        self.reply(fake.status, fake.headers, json.dumps(fake.body).encode())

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
        self.requests = []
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

    def report(self, slug, state):
        next(s for s in self.ha.body if s["entity_id"] == PREFIX + slug)["state"] = state

    def loadpoint(self, **values):
        self.evcc.body["loadpoints"][0].update(values)

    def received(self):
        """The bodies of the deliveries the website got and answered."""
        return [json.loads(request[3]) for request in self.website.requests]

    def config(self, evcc="", entities=""):
        urls = {"website": self.website.url, "ha": self.ha.url, "evcc": self.evcc.url}
        return SETTINGS.format(**urls, evcc_extra=evcc, entities=entities)

    def stop(self):
        for fake in (self.ha, self.evcc, self.website):
            fake.stop()
