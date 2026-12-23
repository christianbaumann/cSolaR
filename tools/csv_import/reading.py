"""Reads every export of a folder. A single bad line stops the whole import."""

import csv
import re
from dataclasses import dataclass
from datetime import date, datetime

from tools.csv_import.clock import BERLIN, Clock
from tools.csv_import.errors import UnreadableExport
from tools.csv_import.layouts import layout_of

NUMBER = re.compile(r"-?\d+(\.\d+)?")
CENTURY = range(2000, 2100)


@dataclass(frozen=True)
class Entry:
    """One row with values. `key` is the UTC start of an interval or a local date."""

    part: str
    key: str
    day: date
    values: dict
    # Of two rows with the same key the higher rank wins.
    rank: tuple


def read_folder(folder):
    paths = sorted(path for path in folder.iterdir() if path.suffix.lower() == ".csv")
    if not paths:
        raise UnreadableExport(f"{folder}: no CSV files")
    return [entry for path in paths for entry in _read_file(path)]


def _read_file(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as file:
            yield from _entries(path.name, csv.reader(file))
    except (OSError, UnicodeError, csv.Error) as error:
        raise UnreadableExport(f"{path.name}: {type(error).__name__}") from None


def _entries(name, lines):
    layout = layout_of(next(lines, []))
    if layout is None:
        raise UnreadableExport(f"{name}: unknown header")
    clock = Clock()
    for cells in lines:
        entry = _checked(name, layout, clock, (lines.line_num, cells))
        if entry.values:
            yield entry


def _checked(name, layout, clock, numbered):
    line, cells = numbered
    try:
        return _entry(name, layout, clock, cells)
    except ValueError as error:
        raise UnreadableExport(f"{name}, line {line}: {error}") from None


def _entry(name, layout, clock, cells):
    if len(cells) != len(layout.columns) + 1:
        raise ValueError("wrong number of cells")
    local = _local(cells[0], layout.time_format)
    key = clock.utc(local) if layout.part == "buckets" else local.date().isoformat()
    rank = (name.startswith("Leistung"), local.date().isoformat() in name, name)
    return Entry(layout.part, key, local.date(), _values(layout.columns, cells[1:]), rank)


def _local(text, time_format):
    try:
        local = datetime.strptime(text, time_format).replace(tzinfo=BERLIN)
    except ValueError:
        raise ValueError("unreadable time") from None
    if local.year not in CENTURY:
        raise ValueError("year out of range")
    return local.replace(tzinfo=None)


def _values(columns, cells):
    values = {}
    for (column, field), text in zip(columns.items(), cells, strict=True):
        if text == "":
            continue
        if not NUMBER.fullmatch(text):
            raise ValueError(f"unreadable number in {column}")
        if field:
            values[field.name] = _number(column, field, text)
    return values


def _number(column, field, text):
    value = round(float(text) * field.scale, 3)
    if not field.minimum <= value <= field.maximum:
        raise ValueError(f"number out of range in {column}")
    return int(value) if value.is_integer() else value
