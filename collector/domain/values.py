"""Sensor states in contract units. Anything unreadable or out of bounds is None, never 0."""

from dataclasses import dataclass

# Bounds of contract/ingest.schema.json.
MAX_WATTS = 1_000_000
MAX_KWH = 1_000_000_000
MAX_PERCENT = 100
DECIMALS = 3


@dataclass(frozen=True)
class Quantity:
    factors: dict
    minimum: float
    maximum: float


POWER = Quantity({"W": 1, "kW": 1000}, -MAX_WATTS, MAX_WATTS)
ENERGY = Quantity({"Wh": 0.001, "kWh": 1, "MWh": 1000}, 0, MAX_KWH)
SIGNED_ENERGY = Quantity(ENERGY.factors, -MAX_KWH, MAX_KWH)
PERCENT = Quantity({"%": 1}, 0, MAX_PERCENT)


@dataclass(frozen=True)
class Reading:
    state: object
    unit: object = None
    # When it was recorded; only readings from Home Assistant's history have it.
    at: object = None


def within(value, minimum, maximum):
    # NaN fails both comparisons.
    return value if minimum <= value <= maximum else None


def convert(reading, quantity):
    try:
        value = float(reading.state) * quantity.factors[reading.unit]
    except (KeyError, TypeError, ValueError):
        return None
    value = within(value, quantity.minimum, quantity.maximum)
    return None if value is None else round(value, DECIMALS)
