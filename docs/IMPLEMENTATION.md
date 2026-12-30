# Initial implementation — 0.1.0

This is the first implemented offline slice. “Complete” below means the bounded component passed the recorded checks; it does not mean the proposed product or evaluation is complete.

## Completed component tasks

| Task | Work | Status | Delivered behavior |
|---|---|---|---|
| C01 | Import JSON and the four CSV tables | Complete for this slice | Strict metadata, headers and exact integer amounts; preserve physical CSV start-row provenance and normalized record pointers. |
| C02 | Reconcile explicit references conservatively | Complete for this slice | Supplier-scoped normalized references, exact balances, overdue dates, duplicate invoices, missing/ambiguous links and field-cited findings. |
| C03 | Package, test and document the slice | Complete for this slice | Independent Python package, packaged existing schema resources, locked dependencies, CLI error behavior, behavioral tests, CI and captured demo evidence. |
| M1 / FR-03 (store slice) | Immutable source hashes and bundle identity | Complete for this slice | Local SQLite store: SHA-256 of exact delivered bytes (CSV: ordered per-file hashes), canonical content digest that excludes physical provenance, identical redelivery is a no-op, reformatted deliveries are recorded under the same identity, and changed content under an existing bundle ID is rejected without storing it. |
| M1 / FR-03 (CLI slice) | Import into the store from the command line | Complete for this slice | `fei import <input> --store <file>` reports `imported`, `known_content_new_delivery` or `already_imported`; a conflict exits 3 and an unusable store exits 4, with JSON errors on stderr. |

Source: [core](../src/finance_exception_investigator/core.py), [contracts/utilities](../src/finance_exception_investigator/common.py), [CLI](../src/finance_exception_investigator/cli.py), [behavioral tests](../tests/test_core.py), [CLI tests](../tests/test_cli.py), [store](../src/finance_exception_investigator/store.py), [store tests](../tests/test_store.py). Runtime selection is recorded in [ADR 0001](decisions/0001-offline-core.md).

## What actually ran

Verified on Python **3.12.13**, Darwin: **27 tests passed, zero failed**, Ruff lint/format checks passed. A wheel was built, installed with locked dependency hashes into a fresh environment and exercised from outside the checkout; its schema files loaded from the installed package. The CLI input/output hashes and implementation-file hashes are in the [verification record](../reports/initial-implementation/verification.json). That file identifies exact tested inputs; expected specifications were not copied into an execution report.

```sh
uv sync --locked
uv run --locked fei reconcile fixtures/development/overdue-partial.bundle.json
uv run --locked ruff check src tests
uv run --locked ruff format --check src tests
uv run --locked pytest
```

Observed demo: The overdue partial-payment case retains its exact outstanding balance and produces a supported overdue finding. Missing or ambiguous records cannot return clear. Duplicate invoices stay in review without choosing one as payment truth.

[Captured output](../reports/initial-implementation/demo-1.json). Test use of authored expected files is restricted to development assertions; application code does not open them. These are component regressions, not independent held-out evaluation or performance measurements.

## Store slice evidence (FR-03)

Commands actually run in this revision: `uv run --locked ruff format src tests`, `uv run --locked ruff check src tests`, `uv run --locked pytest -q`, `python scripts/check_public_docs.py`. Observed: Ruff passed; **36 tests passed** (27 earlier plus 9 in `tests/test_store.py`); the documentation check completed. Python/OS of this run were not separately recorded here, and the wheel/installed-package check is left to the post steps. The earlier verification record above was not regenerated.

Limits: no run, link or finding persistence; no concurrency or crash-recovery testing; bundle versioning is only the rejection of conflicts; CSV delivery bytes are stored in a canonical JSON wrapper rather than the original files; unit tests are not performance or production evidence.

## Command-line import evidence (FR-03) — 26 December 2026

Commands run on Python 3.12.13, Darwin: `uv run --locked ruff format src tests`, `ruff check src tests`, `pytest -q --cov`, `scripts/check_public_docs.py`, and the test suite against a freshly installed wheel. Observed: **44 tests passed** (36 earlier plus 8 in `tests/test_cli.py`) with 91.80% branch-aware coverage. The new tests cover repeat import across separate invocations, a CSV delivery of known content, a rejected conflict that stores nothing, a missing input, a file that is not a SQLite store, an unrelated SQLite database that must gain no tables, and misuse of `--store`.

Limits (the empty-store limit was fixed later; see the 27 December 2026 section): concurrent imports and interrupted writes are not tested. `reconcile` does not read from the store.

## Import leaves no empty store on invalid input — 27 December 2026

Added: `fei import` now validates the input before opening the store, so input that fails validation never creates a store file. No file is ever deleted, which avoids a race between overlapping imports. Two tests were added in `tests/test_cli.py`: one checks that no store file remains after invalid input, the other that an existing store keeps its records.

Commands run on Python 3.12, Darwin: `uv run --locked ruff check src tests`, `ruff format --check src tests`, `pytest -q --cov` and `scripts/check_public_docs.py`. Observed: **46 tests passed** with 91.82% branch-aware coverage; the other checks passed. On the previous code, the first new test fails and the second passes, because existing records were already safe. This supersedes the earlier limit about empty store files, which applied to invalid input only.

Still missing: concurrent imports and interrupted writes are not tested; `reconcile` does not read from the store.

## Multiline CSV provenance tests — 30 December 2026

Added `tests/test_csv_provenance.py` (5 test cases, including one that leading zeros are still accepted). One code change: the CSV importer now rejects an `amount_minor` with more than 19 significant digits (leading zeros are still accepted and ignored). This only bounds the text before `int()`; the per-record value limit of 1,000,000,000,000 is still enforced later by bundle validation. An oversized amount fails with the documented "CSV amount must be integer minor units" error instead of reaching `int()`; a 5,000-digit value previously raised a bare `ValueError` from the interpreter's integer-size limit. One copies the clean-settled CSV fixture, adds an invoice whose quoted `invoice_number` spans two physical lines, and checks that the following invoice reports its true physical start row (rows 2, 3 and 5) with unchanged record pointers and the embedded newline preserved. The second runs the same file with CRLF line endings and expects the same rows.

Commands to run: `uv run --locked ruff check src tests`, `uv run --locked ruff format --check src tests`, `uv run --locked pytest -q`. Observed: **51 tests passed** (46 earlier plus 5 new cases) and the documentation check passed. The multiline and CRLF tests passed on the existing importer, so they confirm current behavior; the oversized-amount cases cover the change above.

Still missing: multiline fields in the other three CSV tables, a quoted field ending the file without a final newline, and lone-CR line endings.

## Relationship to the full plan

M1 and M2 have initial importer/reconciler evidence; M3 has field citations only. Storage idempotency, review workflow and the comparative study remain pending.

The [build plan](03-build-plan.md), [requirements](01-product-requirements.md), [evaluation](04-evaluation.md) and [definition of done](05-definition-of-done.md) remain the release criteria. Planned acceptance registers describe the wider system; partial progress does not replace their full conditions. Documentation checks validate authored artifacts separately from application CI.

## Explicit limits

Only the supplied USD contract and normalized explicit references are supported. Missing-reference fallback matching, durable source snapshots/idempotent imports, human dispositions, exports, UI, optional AI and the held-out comparison are unimplemented. The eight starter bundles are development fixtures.

All example records and observations are synthetic. No network integration or external business action exists in this slice. Financial and property results support human review. No customer impact, trained-model quality, production readiness or independent endorsement is established.

## Next implementation steps

1. Persist runs/findings and add physical multiline CSV provenance tests (source hashes, repeat/conflict handling and CLI import exist; see above).
2. Implement the specified conservative fallback matcher with ambiguity tests, then append reviewer decisions without changing source findings.
3. Add a faithful escaped export and complete the independent evaluation projection before expanding the corpus.

For each step, add meaningful failure-case tests, capture actual output, preserve evidence/time/money boundaries, and update this record with the revision and unresolved limitations. Do not mark the full release complete from component test counts.
