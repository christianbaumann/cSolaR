"""The inverter's own log of 5-minute means, as rows like those of the statistics dumps.

One reply per line: {"series": "logger.minutes_<name>_log_ts", "entries": [[stamp, value]]}; lines
without entries are skipped. Powers are in W, the battery charge level is a fraction.
"""

import json
from datetime import datetime

from tools.csv_import.clock import BERLIN
from tools.gapfill.errors import UnreadableDump

# A stamp ends its 5 minutes on the inverter's clock, which was 7320 s ahead of UTC when measured
# in winter. So of the interval from b, the entry stamped b + 7500 covers 180 s and the one stamped
# b + 7800 the other 120 s.
EARLIER, LATER = 7500, 7800
EARLIER_WEIGHT, LATER_WEIGHT = 0.6, 0.4
# The collector's sensor: the logged series that add up to it.
SENSORS = {
    "all_generators_power": ("ea", "eb"),
    "external_generator_s0_power": ("eext",),
    "inverter_ac_power": ("eac",),
    "consumer_power": ("eload",),
    "grid_power": ("egrid_load", "egrid_feed"),
    "battery_power": ("ebat",),
    "battery_state_of_charge": ("soc",),
}
# The sensors' charge level is in %.
SCALES = {"soc": 100}


def load(path):
    """{sensor: {start in seconds: row}}."""
    try:
        logged = _entries(path)
        return {sensor: _rows(_sums(logged, series)) for sensor, series in SENSORS.items()}
    except (ValueError, KeyError, TypeError, AttributeError):
        raise UnreadableDump(f"{path}: not an inverter log") from None


def _entries(path):
    """{series: {stamp: value}}."""
    found = {}
    with path.open() as lines:
        for line in lines:
            reply = json.loads(line)
            name = reply["series"].removeprefix("logger.minutes_").removesuffix("_log_ts")
            scale = SCALES.get(name, 1)
            entries = reply.get("entries", [])
            found.setdefault(name, {}).update({stamp: value * scale for stamp, value in entries})
    return found


def _sums(logged, series):
    """The stamps every one of the `series` has, so that no sum is partial."""
    parts = [logged.get(name, {}) for name in series]
    shared = set.intersection(*(set(part) for part in parts))
    return {stamp: sum(part[stamp] for part in parts) for stamp in shared}


def _rows(sums):
    """An interval needs both entries overlapping it."""
    rows = {}
    for stamp, value in sums.items():
        start = stamp - EARLIER
        later = sums.get(start + LATER)
        if later is not None and _winter(start):
            rows[start] = {"mean": EARLIER_WEIGHT * value + LATER_WEIGHT * later}
    return rows


def _winter(start):
    """The clock's offset in summer time is not known."""
    return not datetime.fromtimestamp(start, BERLIN).dst()
