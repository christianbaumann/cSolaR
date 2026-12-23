"""The two export layouts, told apart by their header, never by the file name."""

from dataclasses import dataclass

MAX_WATTS = 1_000_000
MAX_KWH = 1_000_000_000
WATTS_PER_KW = 1000


@dataclass(frozen=True)
class Field:
    """A column of the contract, with its bounds after scaling."""

    name: str
    minimum: int
    maximum: int
    scale: int = 1


@dataclass(frozen=True)
class Layout:
    part: str
    time_format: str
    # None: the column is read but not imported.
    columns: dict


def _power(name):
    return Field(name, -MAX_WATTS, MAX_WATTS, WATTS_PER_KW)


def _energy(name):
    return Field(name, 0, MAX_KWH)


POWER = {
    "PV Gesamt": _power("pv"),
    "AC Gesamt": _power("ac"),
    "Verbrauch": _power("consumption"),
    "Netz": _power("grid"),
    "Batterie": _power("battery"),
    "SOC": Field("battery_soc", 0, 100),
}
DAILY = {
    "PV Erzeugung": _energy("pv_kwh"),
    "AC Erzeugung": None,
    "Verbrauch": _energy("consumption_kwh"),
    "Eigenverbrauch": None,
    "Netzeinspeisung": _energy("feed_in_kwh"),
    "Netzbezug": _energy("grid_draw_kwh"),
}
LAYOUTS = (
    Layout("buckets", "%d.%m.%Y %H:%M", POWER),
    # PV Gesamt already includes the external generator.
    Layout("buckets", "%d.%m.%Y %H:%M", POWER | {"Externe Leistung": _power("external")}),
    Layout("days", "%d.%m.%Y", DAILY),
)


def layout_of(header):
    """The layout of a header line, or None."""
    wanted = tuple(header)
    return next((each for each in LAYOUTS if ("category", *each.columns) == wanted), None)
