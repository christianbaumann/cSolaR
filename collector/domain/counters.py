"""The inverter's daily energy counters as the fields of a `days` entry."""

from collector.domain.values import ENERGY, SIGNED_ENERGY, convert, total

# Payload field: the sensors that add up to it.
COUNTERS = {
    "pv_kwh": (
        "generator_a_energy_production_day",
        "generator_b_energy_production_day",
        "external_energy_production_day",
    ),
    "feed_in_kwh": ("grid_energy_production_day",),
    # The inverter's own consumption leaves out what the external generator feeds the house.
    "consumption_kwh": ("consumer_energy_consumption_day", "external_energy_production_day"),
    "grid_draw_kwh": ("grid_energy_consumption_day",),
}
# The inverter counts feed-in downwards.
NEGATIVE = "feed_in_kwh"
DAY_SENSORS = list(dict.fromkeys(sensor for sensors in COUNTERS.values() for sensor in sensors))


def day_values(readings):
    values = {field: _amount(field, readings) for field in COUNTERS}
    return {field: value for field, value in values.items() if value is not None}


def day_peaks(history, start, evening):
    """{sensor: [Reading]} of one day's history to {sensor: the Reading of its final value}.

    Home Assistant puts the last state before `start` first, stamped `start`, however old it
    is. Without a number recorded after `start` there is no data for the day.
    """
    valid = {sensor: _numbers(_own(readings, start)) for sensor, readings in history.items()}
    if not any(item.at > start for readings in valid.values() for item in readings):
        return {}
    return {sensor: _peak(readings, evening) for sensor, readings in valid.items() if readings}


def _own(readings, start):
    """What was recorded that day; the older first item only if the sensor never changed."""
    return [item for item in readings if item.at > start] or readings


def _numbers(readings):
    return [item for item in readings if convert(item, SIGNED_ENERGY) is not None]


def _peak(readings, evening):
    """The largest of the value held at `evening` and those after: the inverter may reset early."""
    held = [item for item in readings if item.at < evening][-1:]
    later = [item for item in readings if item.at >= evening]
    return max(held + later, key=lambda item: abs(convert(item, SIGNED_ENERGY)))


def _amount(field, readings):
    quantity = SIGNED_ENERGY if field == NEGATIVE else ENERGY
    value = total(readings, COUNTERS[field], quantity)
    return None if value is None else abs(value)
