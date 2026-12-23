"""The buffer in one SQLite file. Opened for each step, so a fault of the disk can pass."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import date

from collector.domain.errors import BufferFailed
from collector.domain.ports import OpenDay

SCHEMA = """
CREATE TABLE IF NOT EXISTS samples (start TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS outbox (
    part TEXT, key TEXT, body TEXT, refused INTEGER DEFAULT 0, PRIMARY KEY (part, key)
);
CREATE TABLE IF NOT EXISTS days (
    date TEXT PRIMARY KEY, counters TEXT DEFAULT '{}', late TEXT DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS last_day (id INTEGER PRIMARY KEY, date TEXT);
"""
QUEUE = "INSERT OR REPLACE INTO outbox (part, key, body) VALUES (?, ?, ?)"


class SqliteBuffer:
    def __init__(self, path):
        self._path = path

    @contextmanager
    def _transaction(self):
        try:
            connection = sqlite3.connect(self._path)
            try:
                connection.executescript(SCHEMA)
                with connection:
                    yield connection
            finally:
                connection.close()
        except (sqlite3.Error, ValueError) as error:
            raise BufferFailed(f"{type(error).__name__}: {error}") from None

    def _run(self, statement, *values):
        with self._transaction() as db:
            return db.execute(statement, values).fetchall()

    def add_sample(self, start, values):
        self._run("INSERT INTO samples VALUES (?, ?)", start, json.dumps(values))

    def closed_samples(self, before):
        found = {}
        for start, body in self._run("SELECT * FROM samples WHERE start < ?", before):
            found.setdefault(start, []).append(json.loads(body))
        return found

    def seal(self, start, row):
        with self._transaction() as db:
            db.execute(QUEUE, ("buckets", start, json.dumps(row)))
            db.execute("DELETE FROM samples WHERE start = ?", (start,))

    def open_day(self, day):
        with self._transaction() as db:
            db.execute("INSERT OR IGNORE INTO days (date) VALUES (?)", (day.isoformat(),))
            db.execute("INSERT OR REPLACE INTO last_day VALUES (1, ?)", (day.isoformat(),))

    def last_day(self):
        found = self._run("SELECT date FROM last_day")
        return date.fromisoformat(found[0][0]) if found else None

    def keep_counters(self, day, counters, late):
        with self._transaction() as db:
            query = "SELECT counters, late FROM days WHERE date = ?"
            row = db.execute(query, (day.isoformat(),)).fetchone()
            kept, names = (json.loads(column) for column in row)
            largest = {name: max(value, kept.get(name, value)) for name, value in counters.items()}
            names |= dict.fromkeys(counters if late else (), True)
            update = "UPDATE days SET counters = ?, late = ? WHERE date = ?"
            db.execute(update, (json.dumps(kept | largest), json.dumps(names), day.isoformat()))

    def open_days(self):
        found = self._run("SELECT date, counters, late FROM days ORDER BY date")
        return [
            OpenDay(date.fromisoformat(day), json.loads(counters), frozenset(json.loads(late)))
            for day, counters, late in found
        ]

    def finish_day(self, day, row):
        with self._transaction() as db:
            if row is not None:
                db.execute(QUEUE, ("days", day.isoformat(), json.dumps(row)))
            db.execute("DELETE FROM days WHERE date = ?", (day.isoformat(),))

    def waiting(self, part, limit):
        statement = "SELECT key, body FROM outbox WHERE part = ? AND refused = 0 ORDER BY key"
        found = self._run(f"{statement} LIMIT ?", part, limit)
        return [(key, json.loads(body)) for key, body in found]

    def delivered(self, part, keys):
        with self._transaction() as db:
            rows = [(part, key) for key in keys]
            db.executemany("DELETE FROM outbox WHERE part = ? AND key = ?", rows)

    def refuse(self, part, key):
        self._run("UPDATE outbox SET refused = 1 WHERE part = ? AND key = ?", part, key)
