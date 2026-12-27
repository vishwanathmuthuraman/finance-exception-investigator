"""Offline JSON command-line interface."""

import argparse
import json
import sqlite3
import sys
from pathlib import Path

from . import core
from .common import ContractError, read_json
from .store import BundleStore, ConflictError, NotAStoreError


def _error(code, message, status):
    print(json.dumps({"status": "error", "code": code, "message": message}), file=sys.stderr)
    return status


def _import(source, database):
    if not source.exists():
        raise ContractError("input path does not exist")
    # Validate before touching the store so invalid input never creates a file.
    core.validate_bundle(core.import_csv(source) if source.is_dir() else read_json(source))
    store = BundleStore(database)
    try:
        outcome = store.import_path(source)
    finally:
        store.close()
    if outcome["bundle_created"]:
        status = "imported"
    elif outcome["delivery_recorded"]:
        status = "known_content_new_delivery"
    else:
        status = "already_imported"
    return {"status": status, **outcome}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="fei")
    parser.add_argument("command", choices=["validate", "reconcile", "import"])
    parser.add_argument("input", type=Path)
    parser.add_argument("--store", type=Path, help="SQLite file; required by import only")
    args = parser.parse_args(argv)
    if (args.command == "import") != (args.store is not None):
        parser.error("--store is required by import and accepted by no other command")
    try:
        if args.command == "import":
            result = _import(args.input, args.store)
        else:
            value = core.import_csv(args.input) if args.input.is_dir() else read_json(args.input)
            if args.command == "validate":
                core.validate_bundle(value)
                result = {"status": "valid_input", "scope": "initial_offline_component"}
            else:
                result = core.reconcile(value)
        print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
        return 0
    except ConflictError as exc:
        return _error("conflict", str(exc), 3)
    except NotAStoreError as exc:
        return _error("store_unavailable", str(exc), 4)
    except sqlite3.Error:
        return _error("store_unavailable", "store could not be opened or written", 4)
    except (ContractError, ValueError, OSError) as exc:
        message = str(exc) if isinstance(exc, ContractError) else "unreadable or invalid input"
        return _error("invalid_input", message, 2)
