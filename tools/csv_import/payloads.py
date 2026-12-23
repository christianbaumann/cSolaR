"""Cuts the history into requests the endpoint accepts, and writes or sends them."""

import json
import os

from collector.domain.errors import DeliveryFailed
from tools.csv_import.errors import UnsafeOutput, UploadFailed

# The limits of contract/ingest.schema.json; batches this size stay below 1 MiB.
BATCH_SIZES = {"buckets": 2016, "days": 400}


def payloads(merged):
    batches = []
    for part, size in BATCH_SIZES.items():
        entries = getattr(merged, part)
        batches += [{part: entries[at : at + size]} for at in range(0, len(entries), size)]
    return batches


def upload(batches, website):
    """Stops at the first request the website does not confirm. Sending again is harmless."""
    for number, batch in enumerate(batches, start=1):
        try:
            website.deliver(batch)
        except DeliveryFailed as error:
            where = f"request {number} of {len(batches)}, {_dates(batch)}"
            raise UploadFailed(f"{where}: {error}") from None


def _dates(batch):
    [(part, entries)] = batch.items()
    key = "date" if part == "days" else "time"
    zone = " (UTC)" if part == "buckets" else ""
    return f"{part} {entries[0][key][:10]} to {entries[-1][key][:10]}{zone}"


def write(batches, folder, repository):
    """The payloads hold household data: never inside the repository, except in local/."""
    _check(folder.resolve(), repository)
    folder.mkdir(parents=True, exist_ok=True)
    _discard_earlier(folder)
    for number, batch in enumerate(batches, start=1):
        [part] = batch
        (folder / f"{number:04}-{part}.json").write_text(json.dumps(batch))


def _discard_earlier(folder):
    for part in BATCH_SIZES:
        for path in folder.glob(f"[0-9][0-9][0-9][0-9]-{part}.json"):
            path.unlink()


def _check(folder, repository):
    if _inside(folder, repository) and not _inside(folder, repository / "local"):
        raise UnsafeOutput(f"{folder}: choose a folder outside the repository or under local/")


def _inside(path, folder):
    """Compares files, not names: macOS ignores case."""
    if not folder.exists():
        return path.is_relative_to(folder)
    return any(each.exists() and os.path.samefile(each, folder) for each in (path, *path.parents))
