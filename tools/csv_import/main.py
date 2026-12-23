"""python3 -m tools.csv_import.main FOLDER [--dry-run OUTPUT | --config FILE]"""

import argparse
import sys
from pathlib import Path

from collector.adapters.config import ConfigError
from collector.adapters.website import Website
from tools.csv_import.config import website_settings
from tools.csv_import.errors import ImportFailed
from tools.csv_import.merge import merge
from tools.csv_import.payloads import payloads, upload, write
from tools.csv_import.reading import read_folder

REPOSITORY = Path(__file__).resolve().parents[2]


def main(arguments=None):
    options = _parse(arguments)
    try:
        _run(options)
    except (ImportFailed, ConfigError, OSError) as error:
        print(f"Import failed: {error}", file=sys.stderr)
        return 1
    return 0


def _parse(arguments):
    parser = argparse.ArgumentParser(prog="python3 -m tools.csv_import.main")
    parser.add_argument("folder", type=Path, help="folder with the exported CSV files")
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--dry-run", type=Path, metavar="OUTPUT", help="write the payloads here")
    config = REPOSITORY / "collector/config.toml"
    target.add_argument("--config", type=Path, default=config, help="settings file")
    return parser.parse_args(arguments)


def _run(options):
    merged = merge(read_folder(options.folder))
    _report(merged)
    batches = payloads(merged)
    if options.dry_run:
        write(batches, options.dry_run, REPOSITORY)
        print(f"dry run: {len(batches)} payloads in {options.dry_run}, nothing sent")
    else:
        upload(batches, Website(*website_settings(options.config)))
        print(f"stored: {len(batches)} requests")


def _report(merged):
    missing = ", ".join(map(str, merged.missing_days))
    print(f"power days: {merged.power_days}")
    print(f"missing power days: {len(merged.missing_days)} {missing}".rstrip())
    print(f"daily days: {len(merged.days)}")
    print(f"rows: {merged.rows}")
    print(f"duplicate rows: {merged.duplicates}")
    print(f"conflicting intervals: {merged.conflicts}")
    print(f"conflicting days: {merged.day_conflicts}")


if __name__ == "__main__":
    sys.exit(main())
