"""The inverter's values. Only the total generation is sent, strings and external generator
added up, never the single sources. The external generator is added to the consumption too."""

import re

from collector.domain.counters import DAY_SENSORS
from collector.domain.values import ENERGY, PERCENT, POWER, total

# Payload field: (sensors that add up to it, quantity). Signs are passed on: grid negative =
# feed-in, battery negative = charging.
MEASURED = {
    "pv": (("all_generators_power", "external_generator_s0_power"), POWER),
    "ac": (("inverter_ac_power",), POWER),
    "consumption": (("consumer_power", "external_generator_s0_power"), POWER),
    "grid": (("grid_power",), POWER),
    "battery": (("battery_power",), POWER),
    "battery_soc": (("battery_state_of_charge",), PERCENT),
}
TOTALS = {
    "pv_kwh": (
        ("all_generators_energy_production_total", "external_energy_production_total"),
        ENERGY,
    ),
    "feed_in_kwh": (("grid_energy_production_absolute_total",), ENERGY),
    "consumption_kwh": (
        ("consumer_energy_consumption_total", "external_energy_production_total"),
        ENERGY,
    ),
    "grid_draw_kwh": (("grid_energy_consumption_total",), ENERGY),
}
FAULTS = "faults"
SENSORS = [name for sensors, _ in (*MEASURED.values(), *TOTALS.values()) for name in sensors]
SENSORS += [*DAY_SENSORS, FAULTS]

# The integration joins four bit fields without padding, so no fault reads "0000".
FAULT_BITS = re.compile("[01]{4,128}")
# The longest fault text the contract takes.
MAX_FAULT_TEXT = 128
UNKNOWN_STATES = ("unavailable", "unknown")


def house_values(readings, health):
    values = _converted(readings, MEASURED)
    totals = _converted(readings, TOTALS)
    if totals:
        values["totals"] = totals
    faults = _faults(readings.get(FAULTS), health)
    if faults is not None:
        values["status"] = {"faults": faults}
    return values


def _converted(readings, fields):
    values = {
        field: total(readings, sensors, quantity) for field, (sensors, quantity) in fields.items()
    }
    return {field: value for field, value in values.items() if value is not None}


def _faults(reading, health):
    if reading is None or reading.state in UNKNOWN_STATES:
        return None
    bits = str(reading.state)
    if not FAULT_BITS.fullmatch(bits):
        health.failed(FAULTS, "unexpected format")
        return None
    health.ok(FAULTS)
    return [f"Störung (Code {bits})"[:MAX_FAULT_TEXT]] if "1" in bits else []
