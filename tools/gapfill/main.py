"""python3 -m tools.gapfill.main DUMP... --to INSTANT [--from DATE] [--log PATH] [--output FOLDER]
[--send]"""

import argparse
import sys
from datetime import date, datetime
from pathlib import Path

from collector.adapters.config import ConfigError
from collector.adapters.website import Website
from collector.domain.buckets import INTERVAL_SECONDS
from tools.csv_import.config import website_settings
from tools.csv_import.errors import ImportFailed
from tools.csv_import.payloads import payloads, upload, write
from tools.gapfill import rct_log
from tools.gapfill.convert import convert, midnight
from tools.gapfill.dump import load
from tools.gapfill.errors import EmptyRange, NothingRecovered
from tools.gapfill.report import lines

REPOSITORY = Path(__file__).resolve().parents[2]
# The day after the last one of the CSV history.
FIRST_DAY = date(2026, 11, 2)


def main(arguments=None):
    options = _parser().parse_args(arguments)
    try:
        _run(options)
    except (ImportFailed, ConfigError, OSError) as error:
        print(f"Gap fill failed: {error}", file=sys.stderr)
        return 1
    return 0


def _parser():
    parser = argparse.ArgumentParser(prog="python3 -m tools.gapfill.main")
    parser.add_argument("dumps", type=Path, nargs="+", help="saved statistics, later ones win")
    parser.add_argument("--log", type=Path, help="the inverter's saved 5-minute log")
    _add_range(parser)
    _add_target(parser)
    return parser


def _add_range(parser):
    parser.add_argument(
        "--from", dest="first", type=date.fromisoformat, default=FIRST_DAY, help="first Berlin date"
    )
    parser.add_argument(
        "--to", dest="end", type=_instant, required=True, help="the collector's first interval"
    )


def _add_target(parser):
    output = REPOSITORY / "local/gapfill/payloads"
    parser.add_argument("--output", type=Path, default=output, help="folder for the payloads")
    parser.add_argument("--send", action="store_true", help="also send them to the website")
    config = REPOSITORY / "collector/config.toml"
    parser.add_argument("--config", type=Path, default=config, help="settings file for --send")


def _instant(text):
    at = datetime.fromisoformat(text)
    if at.tzinfo is None or at.timestamp() % INTERVAL_SECONDS:
        raise argparse.ArgumentTypeError("needs a time zone and the start of a 5-minute interval")
    return int(at.timestamp())


def _run(options):
    if midnight(options.first) >= options.end:
        raise EmptyRange("--to is not after the start of --from")
    gap = convert(_series(options), options.first, options.end)
    print("\n".join(lines(gap.report)))
    _deliver(_batches(gap), options)


def _series(options):
    series = load(options.dumps)
    if options.log:
        series["log"] = rct_log.load(options.log)
    return series


def _batches(gap):
    batches = payloads(gap)
    if not batches:
        raise NothingRecovered("nothing to recover in the dumps; no file was changed")
    return batches


def _deliver(batches, options):
    write(batches, options.output, REPOSITORY)
    print(f"{len(batches)} payloads in {options.output}")
    if not options.send:
        print("nothing sent")
        return
    upload(batches, Website(*website_settings(options.config)))
    print(f"stored: {len(batches)} requests")


if __name__ == "__main__":
    sys.exit(main())
