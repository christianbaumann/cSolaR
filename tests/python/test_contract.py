import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

CONTRACT = Path(__file__).parents[2] / "contract"
SCHEMA = json.loads((CONTRACT / "ingest.schema.json").read_text())
EXAMPLES = sorted((CONTRACT / "examples").glob("*.json"))


def is_valid(payload):
    return Draft202012Validator(SCHEMA).is_valid(payload)


def test_schema_is_well_formed():
    Draft202012Validator.check_schema(SCHEMA)


def test_each_payload_part_has_an_example():
    assert {path.stem for path in EXAMPLES} == set(SCHEMA["properties"])


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda path: path.name)
def test_example_passes(path):
    Draft202012Validator(SCHEMA).validate(json.loads(path.read_text()))


@pytest.mark.parametrize(
    "payload",
    [
        {"live": {"time": "2026-06-01T10:00:30Z", "pv": "4 kW"}},
        {"buckets": [{"time": "2026-06-01T10:00:00+02:00"}]},
        {"buckets": [{"time": "2026-06-01T10:02:00Z"}]},
        {"days": [{"date": "2026-06-01", "pv_kwh": -1}]},
        {"days": [{"date": "2026-06-01", "pv_wh": 3200}]},
        {"days": [{"date": "2026-13-45"}]},
        {"days": [{"date": "2026-04-31"}]},
        {"live": {"time": "2026-99-99T99:00:00Z"}},
        {"live": {"time": "2026-06-01T24:00:00Z"}},
        {"buckets": [{"time": "2026-02-30T10:00:00Z"}]},
    ],
    ids=[
        "unit type",
        "not UTC",
        "off grid",
        "negative energy",
        "unknown field",
        "no such month",
        "no such day",
        "no such instant",
        "hour 24",
        "no such bucket day",
    ],
)
def test_bad_payload_fails(payload):
    assert not is_valid(payload)
