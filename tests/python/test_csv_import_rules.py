import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from collector.domain.errors import DeliveryFailed
from tests.python import csv_exports as exports
from tools.csv_import.errors import UnreadableExport, UploadFailed
from tools.csv_import.main import main
from tools.csv_import.merge import merge
from tools.csv_import.payloads import payloads, upload, write
from tools.csv_import.reading import read_folder

ROOT = Path(__file__).parents[2]
SCHEMA = json.loads((ROOT / "contract/ingest.schema.json").read_text())
NOON = "01.06.2025 12:00"


def merged(folder):
    return merge(read_folder(folder))


def buckets(folder):
    return merged(folder).buckets


def test_a_power_export_without_the_external_column_is_read(tmp_path):
    columns = exports.POWER[:-1]
    exports.write(tmp_path, "Leistung-1.csv", columns, [(NOON, {"SOC": "55"})])

    assert buckets(tmp_path) == [{"time": "2025-06-01T10:00:00Z", "battery_soc": 55}]


def test_every_column_has_its_field(tmp_path):
    cells = dict(zip(exports.POWER, ["1", "2", "-0.1", "0.3", "-0.4", "50", "0.6"], strict=True))
    exports.power(tmp_path, "Leistung-1.csv", (NOON, cells))
    [bucket] = buckets(tmp_path)

    fields = ("pv", "ac", "consumption", "grid", "battery", "battery_soc", "external")
    assert [bucket[field] for field in fields] == [1000, 2000, -100, 300, -400, 50, 600]


def test_every_daily_column_has_its_field(tmp_path):
    cells = dict(zip(exports.DAILY, ["1", "2", "3", "4", "5", "6"], strict=True))
    exports.daily(tmp_path, "Energie-1.csv", ("01.06.2025", cells))

    expected = {"pv_kwh": 1, "consumption_kwh": 3, "feed_in_kwh": 5, "grid_draw_kwh": 6}
    assert merged(tmp_path).days == [{"date": "2025-06-01", **expected}]


def test_a_row_without_values_is_skipped(tmp_path):
    exports.power(tmp_path, "Leistung-1.csv", (NOON, {}))
    exports.daily(tmp_path, "Energie-1.csv", ("01.06.2025", {"Eigenverbrauch": "1"}))

    assert payloads(merged(tmp_path)) == []


def test_the_file_named_after_the_row_date_wins(tmp_path):
    exports.power(tmp_path, "Energie-2025-06-01.csv", exports.pv(NOON, 1))
    exports.power(tmp_path, "Energie-2025-06-02.csv", exports.pv(NOON, 2))

    assert buckets(tmp_path)[0]["pv"] == 1000


def test_else_the_last_file_name_wins(tmp_path):
    exports.power(tmp_path, "Energie-2025-06-03.csv", exports.pv(NOON, 2))
    exports.power(tmp_path, "Energie-2025-06-02.csv", exports.pv(NOON, 1))

    assert buckets(tmp_path)[0]["pv"] == 2000


def test_equal_rows_count_as_duplicates_without_a_conflict(tmp_path):
    exports.power(tmp_path, "Leistung-1.csv", exports.pv(NOON, 1), exports.pv(NOON, 1))
    result = merged(tmp_path)

    assert (result.rows, result.duplicates, result.conflicts) == (2, 1, 0)


def test_a_repeated_row_inside_the_autumn_hour_does_not_start_the_second_one(tmp_path):
    row = exports.pv("26.10.2025 02:00", 1)
    exports.power(tmp_path, "Leistung-1.csv", row, row)

    assert [bucket["time"] for bucket in buckets(tmp_path)] == ["2025-10-26T00:00:00Z"]


@pytest.mark.parametrize(
    "row",
    [
        ("30.03.2025 02:00", {"PV Gesamt": "1"}),
        ("01.06.2025 12:01", {"PV Gesamt": "1"}),
        ("2025-06-01 12:00", {"PV Gesamt": "1"}),
        ("01.06.2025 12:05", {"PV Gesamt": "nan"}),
        ("01.06.2025 12:05", {"PV Gesamt": "1001"}),
        ("01.06.2025 12:05", {"SOC": "101"}),
    ],
    ids=["nonexistent", "off-grid", "time-format", "not-a-number", "too-high", "soc"],
)
def test_a_bad_row_is_named_by_file_and_line(tmp_path, row):
    exports.power(tmp_path, "Leistung-1.csv", exports.pv(NOON, 1), row)

    with pytest.raises(UnreadableExport, match=r"Leistung-1\.csv, line 3: "):
        read_folder(tmp_path)


@pytest.mark.parametrize(
    "content",
    [b"", b"\xff\xfe", b"category,PV Erzeugung\n"],
    ids=["empty", "not-utf-8", "header"],
)
def test_an_unreadable_file_is_named(tmp_path, content):
    (tmp_path / "Leistung-1.csv").write_bytes(content)

    with pytest.raises(UnreadableExport, match=r"Leistung-1\.csv"):
        read_folder(tmp_path)


def test_a_row_with_missing_cells_is_refused(tmp_path):
    exports.power(tmp_path, "Leistung-1.csv")
    with (tmp_path / "Leistung-1.csv").open("a") as file:
        file.write(f"{NOON},1\n")

    with pytest.raises(UnreadableExport, match="line 2"):
        read_folder(tmp_path)


def test_a_folder_without_exports_is_refused(tmp_path):
    with pytest.raises(UnreadableExport, match="no CSV files"):
        read_folder(tmp_path)


def largest_bucket(number):
    fields = ("pv", "ac", "consumption", "grid", "battery", "battery_soc", "external")
    return {"time": f"2025-06-01T{number:08}Z", **dict.fromkeys(fields, -999999.999)}


def test_batches_stay_within_the_limits_of_the_endpoint():
    class Result:
        buckets = [largest_bucket(number) for number in range(2017)]
        days = [{"date": "2025-06-01"}] * 401

    batches = payloads(Result)

    sizes = [(part, len(entries)) for batch in batches for part, entries in batch.items()]
    assert sizes == [("buckets", 2016), ("buckets", 1), ("days", 400), ("days", 1)]
    assert max(len(json.dumps(batch).encode()) for batch in batches) <= 1_048_576


def test_the_payloads_pass_the_schema(tmp_path):
    cells = {"PV Gesamt": "1.234", "Verbrauch": "-0.1", "SOC": "100"}
    exports.power(tmp_path, "Leistung-1.csv", (NOON, cells))
    exports.daily(tmp_path, "Energie-1.csv", ("01.06.2025", {"Netzbezug": "0"}))

    batches = payloads(merged(tmp_path))

    assert len(batches) == 2
    for batch in batches:
        Draft202012Validator(SCHEMA).validate(batch)


def test_a_failed_delivery_names_the_dates():
    class Refusing:
        def deliver(self, payload):
            raise DeliveryFailed("refused")

    batch = {"days": [{"date": "2025-06-01"}, {"date": "2025-06-09"}]}

    with pytest.raises(UploadFailed, match="2025-06-01 to 2025-06-09"):
        upload([batch], Refusing())


def test_the_dates_of_refused_intervals_are_marked_as_utc():
    class Refusing:
        def deliver(self, payload):
            raise DeliveryFailed("refused")

    batch = {"buckets": [{"time": "2025-05-31T22:00:00Z"}]}

    with pytest.raises(UploadFailed, match=r"2025-05-31 to 2025-05-31 \(UTC\)"):
        upload([batch], Refusing())


@pytest.mark.parametrize("inside", ["payloads", "web/payloads", "."])
def test_a_dry_run_writes_no_household_data_into_the_repository(tmp_path, capsys, inside):
    exports.power(tmp_path, "Leistung-1.csv", exports.pv(NOON, 1))

    assert main([str(tmp_path), "--dry-run", str(ROOT / inside)]) == 1
    assert "outside the repository" in capsys.readouterr().err
    assert not (ROOT / "payloads").exists()


@pytest.mark.parametrize(
    "settings",
    ["", '[website]\nurl = "ftp://example.org"\ntoken = "x"', '[website]\nurl = "http://a"'],
    ids=["empty", "url", "no-token"],
)
def test_a_bad_setting_is_reported_without_its_value(tmp_path, capsys, settings):
    exports.power(tmp_path, "Leistung-1.csv", exports.pv(NOON, 1))
    config = tmp_path / "config.toml"
    config.write_text(settings)

    assert main([str(tmp_path), "--config", str(config)]) == 1
    error = capsys.readouterr().err
    assert "setting website." in error
    assert "example.org" not in error


def test_an_upper_case_suffix_is_read_too(tmp_path):
    (tmp_path / "Leistung-1.CSV").write_text("junk\n")

    with pytest.raises(UnreadableExport, match=r"Leistung-1\.CSV"):
        read_folder(tmp_path)


def test_the_power_export_beats_a_file_named_after_the_date(tmp_path):
    exports.power(tmp_path, "Leistung-1.csv", exports.pv(NOON, 1))
    exports.power(tmp_path, "Verbrauch-2025-06-01.csv", exports.pv(NOON, 2))

    assert buckets(tmp_path)[0]["pv"] == 1000


def test_watts_carry_no_floating_point_noise(tmp_path):
    exports.power(tmp_path, "Leistung-1.csv", exports.pv(NOON, "1.001"))

    assert buckets(tmp_path)[0]["pv"] == 1001


def dry_run(folder, output):
    return main([str(folder), "--dry-run", str(output)])


def test_a_dry_run_replaces_the_payloads_of_an_earlier_one(tmp_path):
    exports.power(tmp_path, "Leistung-1.csv", exports.pv(NOON, 1))
    output = tmp_path / "out"
    output.mkdir()
    (output / "0007-buckets.json").write_text("{}")
    (output / "notes.json").write_text("{}")

    assert dry_run(tmp_path, output) == 0
    assert sorted(path.name for path in output.iterdir()) == ["0001-buckets.json", "notes.json"]


def more_rows_than_a_batch_holds():
    start = datetime(2025, 6, 1, tzinfo=UTC)
    times = (start + timedelta(minutes=5 * number) for number in range(2017))
    return [(f"{time:%d.%m.%Y %H:%M}", {"SOC": "1"}) for time in times]


def test_every_batch_of_a_dry_run_has_its_own_file(tmp_path):
    exports.power(tmp_path, "Leistung-1.csv", *more_rows_than_a_batch_holds())

    assert dry_run(tmp_path, tmp_path / "out") == 0
    assert len(list((tmp_path / "out").iterdir())) == 2


@pytest.mark.parametrize("output", ["web/dry-run", "local/../web/dry-run"])
def test_a_relative_output_is_resolved_before_it_is_judged(tmp_path, monkeypatch, capsys, output):
    exports.power(tmp_path, "Leistung-1.csv", exports.pv(NOON, 1))
    monkeypatch.chdir(ROOT)

    assert dry_run(tmp_path, output) == 1
    assert "outside the repository" in capsys.readouterr().err


def test_local_may_hold_a_dry_run(tmp_path):
    repository = tmp_path / "repository"
    (repository / "local").mkdir(parents=True)

    write([{"days": []}], repository / "local/out", repository)

    assert (repository / "local/out/0001-days.json").exists()


def test_a_malformed_url_is_reported_as_a_setting(tmp_path, capsys):
    exports.power(tmp_path, "Leistung-1.csv", exports.pv(NOON, 1))
    config = tmp_path / "config.toml"
    config.write_text('[website]\nurl = "http://[secret"\ntoken = "x"\n')

    assert main([str(tmp_path), "--config", str(config)]) == 1
    error = capsys.readouterr().err
    assert "setting website.url" in error
    assert "secret" not in error


def test_a_missing_folder_is_reported(tmp_path, capsys):
    assert dry_run(tmp_path / "nowhere", tmp_path / "out") == 1
    assert "Import failed" in capsys.readouterr().err
