"""Synthetic exports in the layout of the former portal."""

POWER = ("PV Gesamt", "AC Gesamt", "Verbrauch", "Netz", "Batterie", "SOC", "Externe Leistung")
DAILY = (
    "PV Erzeugung",
    "AC Erzeugung",
    "Verbrauch",
    "Eigenverbrauch",
    "Netzeinspeisung",
    "Netzbezug",
)


def write(folder, name, columns, rows):
    """`rows` are (time, {column: text}); a column not given stays empty."""
    lines = [("category", *columns)]
    lines += [(time, *(cells.get(column, "") for column in columns)) for time, cells in rows]
    text = "".join(",".join(line) + "\n" for line in lines)
    (folder / name).write_text(text, encoding="utf-8-sig")


def power(folder, name, *rows):
    write(folder, name, POWER, rows)


def daily(folder, name, *rows):
    write(folder, name, DAILY, rows)


def pv(time, kw):
    return time, {"PV Gesamt": str(kw)}
