"""The car at the charge point."""

from dataclasses import dataclass

from collector.domain.values import MAX_PERCENT, MAX_WATTS, within

MAX_NAME = 64


@dataclass(frozen=True)
class Loadpoint:
    """What the charge point reports, unchecked."""

    connected: object = None
    charging: object = None
    power: object = None
    soc: object = None
    title: object = None


@dataclass(frozen=True)
class CarSettings:
    name: str | None = None
    charge_level: bool = True


def car_values(loadpoint, settings):
    values = {
        "connected": _flag(loadpoint.connected),
        "charging": _flag(loadpoint.charging),
        "power": _number(loadpoint.power, MAX_WATTS),
    }
    if values["connected"] is False:
        values["charging"] = False
    if values["connected"]:
        values |= _plugged_in(loadpoint, settings)
    return {field: value for field, value in values.items() if value is not None}


def _plugged_in(loadpoint, settings):
    name = settings.name or loadpoint.title
    usable = isinstance(name, str) and 0 < len(name) <= MAX_NAME
    # 0 is what evcc reports while it does not know the charge level.
    soc = _number(loadpoint.soc, MAX_PERCENT) if settings.charge_level else None
    return {"name": name if usable else None, "soc": soc or None}


def _flag(value):
    return value if isinstance(value, bool) else None


def _number(value, maximum):
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return within(value, 0, maximum)
