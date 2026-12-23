"""The settings file. Messages name the setting, never its value."""

import re
import tomllib
from dataclasses import dataclass
from urllib.parse import urlsplit

from collector.domain.car import MAX_NAME, CarSettings
from collector.domain.house import SENSORS

ENTITY_PREFIX = "sensor.rct_power_storage_"
# Printable ASCII without spaces: anything else cannot go into an HTTP header or URL.
PLAIN = re.compile(r"[!-~]+")
URL = re.compile(r"https?://[!-~]+")
URL_SETTINGS = ("website.url", "home_assistant.url", "evcc.url")


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Settings:
    website_url: str
    website_token: str
    home_assistant_url: str
    home_assistant_token: str
    entities: dict
    evcc_url: str
    loadpoint: str | None
    car: CarSettings


def load(path):
    data = _parse(path)
    _check_urls(data)
    return Settings(
        **_connections(data),
        entities=_entities(data),
        loadpoint=_optional(data, "evcc.loadpoint", str),
        car=_car(data),
    )


def _connections(data):
    return {
        "website_url": _required(data, "website.url", URL),
        "website_token": _required(data, "website.token", PLAIN),
        "home_assistant_url": _required(data, "home_assistant.url", URL),
        "home_assistant_token": _required(data, "home_assistant.token", PLAIN),
        "evcc_url": _required(data, "evcc.url", URL),
    }


def _parse(path):
    try:
        with open(path, "rb") as file:
            return tomllib.load(file)
    except OSError as error:
        raise ConfigError(f"{path}: {error.strerror}") from None
    except ValueError as error:
        raise ConfigError(f"{path}: {error}") from None


def _lookup(data, name):
    for key in name.split("."):
        data = data.get(key) if isinstance(data, dict) else None
    return data


def _required(data, name, pattern):
    value = _lookup(data, name)
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ConfigError(f"setting {name} is missing or malformed")
    return value


def _check_urls(data):
    for name in URL_SETTINGS:
        try:
            # Reading the port parses it, which rejects what a request would choke on.
            _ = urlsplit(_required(data, name, URL)).port
        except ValueError:
            raise ConfigError(f"setting {name} is missing or malformed") from None


def _optional(data, name, kind, default=None):
    value = _lookup(data, name)
    if value is None:
        return default
    if not isinstance(value, kind):
        raise ConfigError(f"setting {name} has the wrong type")
    return value


def _entities(data):
    given = _optional(data, "home_assistant.entities", dict, {})
    unknown = sorted(set(given) - set(SENSORS))
    if unknown or not all(isinstance(entity, str) for entity in given.values()):
        raise ConfigError(f"setting home_assistant.entities is invalid: {', '.join(unknown)}")
    return {sensor: given.get(sensor, ENTITY_PREFIX + sensor) for sensor in SENSORS}


def _car(data):
    name = _optional(data, "evcc.vehicle_name", str)
    if name is not None and len(name) > MAX_NAME:
        raise ConfigError(f"setting evcc.vehicle_name is longer than {MAX_NAME} characters")
    return CarSettings(name, _optional(data, "evcc.charge_level", bool, True))
