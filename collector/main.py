"""Sends the values of house and car to the website every 30 seconds.

python3 -m collector.main [settings file]
"""

import logging
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

from collector.adapters.buffer import SqliteBuffer
from collector.adapters.config import ConfigError, load
from collector.adapters.evcc import Evcc
from collector.adapters.home_assistant import HomeAssistant
from collector.adapters.website import Website
from collector.domain.backlog import Backlog
from collector.domain.collector import Collector
from collector.domain.days import DayBook
from collector.domain.health import LOG, Health
from collector.domain.history import History
from collector.domain.schedule import run_every

INTERVAL_SECONDS = 30
DEFAULT_SETTINGS = Path(__file__).with_name("config.toml")
BUFFER_NAME = "buffer.sqlite3"


def buffer_path(settings_path):
    """In the service's state directory, else next to the settings file."""
    directory = os.environ.get("STATE_DIRECTORY") or Path(settings_path).parent
    return Path(directory) / BUFFER_NAME


def build(path, now):
    settings = load(path)
    health = Health()
    house = HomeAssistant(settings, health)
    car = Evcc(settings.evcc_url, settings.loadpoint)
    website = Website(settings.website_url, settings.website_token)
    buffer = SqliteBuffer(buffer_path(path))
    history = History(buffer, DayBook(buffer, house, health), Backlog(buffer, website, health))
    return Collector(house, car, website, now, history, settings.car, health)


def guarded(job):
    """A defect in one reading must not end the loop."""

    def run():
        try:
            job()
        except Exception as error:
            # No traceback: it could show values of the household.
            LOG.error("reading failed: %s", type(error).__name__)

    return run


def main(arguments):
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    path = arguments[0] if arguments else DEFAULT_SETTINGS
    try:
        collector = build(path, lambda: datetime.now(UTC))
    except ConfigError as error:
        LOG.error("%s", error)
        return 1
    run_every(INTERVAL_SECONDS, guarded(collector.take_reading))


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(0)
