import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from finance_exception_investigator.cli import main
from finance_exception_investigator.common import ContractError, read_json

ROOT = Path(__file__).resolve().parents[1]


def test_documented_command_emits_json(capsys):
    assert main(["reconcile", str(ROOT / "fixtures/development/clean-settled.bundle.json")]) == 0
    assert json.loads(capsys.readouterr().out)["schema_version"] == "0.1"


def test_invalid_file_exits_without_claiming_success(tmp_path, capsys):
    path = tmp_path / "invalid.json"
    path.write_text("{}")
    assert main(["reconcile", str(path)]) == 2
    output = capsys.readouterr()
    assert not output.out
    assert json.loads(output.err)["status"] == "error"


def test_duplicate_json_keys_rejected(tmp_path):
    path = tmp_path / "duplicate.json"
    path.write_text('{"currency":"USD","currency":"INR"}')
    with pytest.raises(ContractError, match="duplicate JSON"):
        read_json(path)


def test_nonfinite_json_rejected(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_text('{"amount_minor":NaN}')
    with pytest.raises(ContractError):
        read_json(path)


CLEAN = ROOT / "fixtures/development/clean-settled.bundle.json"


def run_import(source, database, capsys):
    status = main(["import", str(source), "--store", str(database)])
    captured = capsys.readouterr()
    return status, json.loads(captured.out or captured.err), captured


def rows(database, table):
    with closing(sqlite3.connect(database)) as db:
        return db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_import_then_repeat_keeps_one_record_across_invocations(tmp_path, capsys):
    database = tmp_path / "store.db"
    status, first, _ = run_import(CLEAN, database, capsys)
    assert (status, first["status"]) == (0, "imported")
    status, second, _ = run_import(CLEAN, database, capsys)
    assert (status, second["status"]) == (0, "already_imported")
    assert second["content_digest"] == first["content_digest"]
    assert (rows(database, "bundles"), rows(database, "deliveries")) == (1, 1)


def test_import_csv_of_known_content_records_only_the_delivery(tmp_path, capsys):
    database = tmp_path / "store.db"
    _, first, _ = run_import(CLEAN, database, capsys)
    status, second, _ = run_import(ROOT / "fixtures/csv/clean-settled", database, capsys)
    assert (status, second["status"]) == (0, "known_content_new_delivery")
    assert second["content_digest"] == first["content_digest"]
    assert (rows(database, "bundles"), rows(database, "deliveries")) == (1, 2)


def test_conflicting_import_has_its_own_exit_status_and_stores_nothing(tmp_path, capsys):
    database = tmp_path / "store.db"
    run_import(CLEAN, database, capsys)
    changed = json.loads(CLEAN.read_text())
    changed["orders"][0]["amount_minor"] += 1
    path = tmp_path / "changed.json"
    path.write_text(json.dumps(changed))
    status, error, captured = run_import(path, database, capsys)
    assert (status, error["code"]) == (3, "conflict")
    assert not captured.out
    assert (rows(database, "bundles"), rows(database, "deliveries")) == (1, 1)


def test_missing_input_does_not_create_a_store(tmp_path, capsys):
    database = tmp_path / "store.db"
    status, error, _ = run_import(tmp_path / "absent.json", database, capsys)
    assert (status, error["code"]) == (2, "invalid_input")
    assert not database.exists()


def test_invalid_input_does_not_leave_a_new_store(tmp_path, capsys):
    database = tmp_path / "store.db"
    bad = tmp_path / "invalid.json"
    bad.write_text("{}")
    status, error, _ = run_import(bad, database, capsys)
    assert (status, error["code"]) == (2, "invalid_input")
    assert not database.exists()


def test_invalid_input_keeps_an_existing_store(tmp_path, capsys):
    database = tmp_path / "store.db"
    run_import(CLEAN, database, capsys)
    bad = tmp_path / "invalid.json"
    bad.write_text("{}")
    status, _, _ = run_import(bad, database, capsys)
    assert status == 2
    assert (rows(database, "bundles"), rows(database, "deliveries")) == (1, 1)


def test_file_that_is_not_a_store_is_reported_and_left_unchanged(tmp_path, capsys):
    database = tmp_path / "notes.txt"
    database.write_text("not a database " * 100)
    before = database.read_bytes()
    status, error, _ = run_import(CLEAN, database, capsys)
    assert (status, error["code"]) == (4, "store_unavailable")
    assert database.read_bytes() == before


def test_unrelated_database_is_refused_and_gains_no_tables(tmp_path, capsys):
    database = tmp_path / "other.db"
    with closing(sqlite3.connect(database)) as db:
        db.execute("CREATE TABLE unrelated (value TEXT)")
        db.commit()
    before = database.read_bytes()
    status, error, _ = run_import(CLEAN, database, capsys)
    assert (status, error["code"]) == (4, "store_unavailable")
    assert database.read_bytes() == before


@pytest.mark.parametrize(
    "arguments",
    [["import", str(CLEAN)], ["reconcile", str(CLEAN), "--store", "unused.db"]],
)
def test_store_option_belongs_to_import_only(arguments, capsys):
    with pytest.raises(SystemExit) as stopped:
        main(arguments)
    assert stopped.value.code == 2
    assert not capsys.readouterr().out
