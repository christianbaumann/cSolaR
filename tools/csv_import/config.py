"""The [website] part of the collector's settings file; the rest is not needed here."""

import tomllib
from urllib.parse import urlsplit

from collector.adapters.config import PLAIN, URL, ConfigError

PATTERNS = {"url": URL, "token": PLAIN}


def website_settings(path):
    """The url and token. Messages name the setting, never its value."""
    try:
        with open(path, "rb") as file:
            section = tomllib.load(file).get("website")
    except OSError as error:
        raise ConfigError(f"{path}: {error.strerror}") from None
    except ValueError:
        raise ConfigError(f"{path}: not a settings file") from None
    url, token = [_required(section, name) for name in PATTERNS]
    _check_url(url)
    return url, token


def _check_url(url):
    try:
        # Reading the port parses it, which rejects what a request would choke on.
        _ = urlsplit(url).port
    except ValueError:
        raise ConfigError("setting website.url is missing or malformed") from None


def _required(section, name):
    value = section.get(name) if isinstance(section, dict) else None
    if not isinstance(value, str) or not PATTERNS[name].fullmatch(value):
        raise ConfigError(f"setting website.{name} is missing or malformed")
    return value
