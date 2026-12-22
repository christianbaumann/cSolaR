import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

CONTRACT = Path(__file__).parents[2] / "contract"
SCHEMA = json.loads((CONTRACT / "ingest.schema.json").read_text())
EXAMPLES = sorted((CONTRACT / "examples").glob("*.json"))
INVALID = sorted((CONTRACT / "invalid").glob("*.json"))


def is_valid(payload):
    return Draft202012Validator(SCHEMA).is_valid(payload)


def test_schema_is_well_formed():
    Draft202012Validator.check_schema(SCHEMA)


def test_each_payload_part_has_an_example():
    assert {path.stem for path in EXAMPLES} == set(SCHEMA["properties"])


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda path: path.name)
def test_example_passes(path):
    Draft202012Validator(SCHEMA).validate(json.loads(path.read_text()))


@pytest.mark.parametrize("path", INVALID, ids=lambda path: path.stem)
def test_bad_payload_fails(path):
    assert not is_valid(json.loads(path.read_text()))
