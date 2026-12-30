import shutil
from pathlib import Path

import pytest

from finance_exception_investigator.common import ContractError
from finance_exception_investigator.core import import_csv

ROOT = Path(__file__).resolve().parents[1]


def _copy(tmp_path):
    target = tmp_path / "bundle"
    shutil.copytree(ROOT / "fixtures/csv/clean-settled", target)
    return target


def _add_invoices(directory, newline):
    path = directory / "invoices.csv"
    lines = path.read_bytes().decode().splitlines()
    head = lines[1].split(",")
    # Columns 5.. are record_id, supplier_id, invoice_number, ...
    second = head.copy()
    second[5] = "I2"
    second[7] = '"INV-002' + newline + 'continued"'
    third = head.copy()
    third[5] = "I3"
    third[7] = "INV-003"
    text = newline.join([lines[0], lines[1], ",".join(second), ",".join(third)]) + newline
    path.write_bytes(text.encode())


def test_quoted_multiline_field_keeps_physical_start_rows(tmp_path):
    directory = _copy(tmp_path)
    _add_invoices(directory, "\n")
    invoices = import_csv(directory)["invoices"]
    assert [row["source"]["row"] for row in invoices] == [2, 3, 5]
    assert [row["source"]["pointer"] for row in invoices] == [
        "/invoices/0",
        "/invoices/1",
        "/invoices/2",
    ]
    assert invoices[1]["invoice_number"] == "INV-002\ncontinued"


@pytest.mark.parametrize("digits", [20, 5000])
def test_oversized_csv_amount_is_a_contract_error(tmp_path, digits):
    directory = _copy(tmp_path)
    path = directory / "invoices.csv"
    text = path.read_bytes().decode().replace(",10000", "," + "9" * digits)
    path.write_bytes(text.encode())
    with pytest.raises(ContractError, match="integer minor units"):
        import_csv(directory)


@pytest.mark.parametrize("padding", [22, 5000])
def test_leading_zeros_in_csv_amount_are_still_accepted(tmp_path, padding):
    directory = _copy(tmp_path)
    path = directory / "invoices.csv"
    text = path.read_bytes().decode().replace(",10000", "," + "0" * padding + "10000")
    path.write_bytes(text.encode())
    assert import_csv(directory)["invoices"][0]["amount_minor"] == 10000


def test_crlf_line_endings_give_same_rows(tmp_path):
    directory = _copy(tmp_path)
    _add_invoices(directory, "\r\n")
    invoices = import_csv(directory)["invoices"]
    assert [row["source"]["row"] for row in invoices] == [2, 3, 5]
