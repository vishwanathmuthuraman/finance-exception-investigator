<p align="center"><img src="docs/assets/brand/logo.svg" width="88" height="88" alt="ReconcileTrail logo"></p>

# ReconcileTrail — Financial reconciliation research

<p align="center"><img src="docs/assets/brand/banner.svg" width="100%" alt="ReconcileTrail: Follow the mismatch. Keep the source in sight. Exact amounts, Source references, Unresolved evidence. Offline research components."></p>

[![Implementation checks](https://github.com/vishwanathmuthuraman/finance-exception-investigator/actions/workflows/implementation.yml/badge.svg?branch=main)](https://github.com/vishwanathmuthuraman/finance-exception-investigator/actions/workflows/implementation.yml)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square)](pyproject.toml)
[![Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-68b89b?style=flat-square)](LICENSE)
[![Documentation integrity](https://github.com/vishwanathmuthuraman/finance-exception-investigator/actions/workflows/docs.yml/badge.svg?branch=main)](https://github.com/vishwanathmuthuraman/finance-exception-investigator/actions/workflows/docs.yml)
[![Branch coverage: at least 85%, enforced in CI](https://img.shields.io/badge/branch_coverage-%E2%89%A585%25_enforced-2ea44f?style=flat-square)](https://github.com/vishwanathmuthuraman/finance-exception-investigator/actions/workflows/implementation.yml)
[![Cite this software](https://img.shields.io/badge/cite-CITATION.cff-4c6ef5?style=flat-square)](CITATION.cff)
[![ORCID 0009-0001-1155-8929](https://img.shields.io/badge/ORCID-0009--0001--1155--8929-A6CE39?style=flat-square&logo=orcid&logoColor=white)](https://orcid.org/0009-0001-1155-8929)

[Quick start](#run-the-initial-implementation) · [Implemented scope](docs/IMPLEMENTATION.md) · [Architecture](docs/02-architecture.md) · [Evaluation](docs/04-evaluation.md) · [Contribute](CONTRIBUTING.md)

---

**Can a reviewer trace a financial mismatch from its amount to the records that explain it?**

Use deterministic reconciliation to establish the exception, then attach record-linked explanations and a reviewable evidence trail.

**Stage: initial offline implementation.** Runnable Python components, synthetic demos and behavioral tests are available. The complete workflow, predictive/model evaluation and production product remain pending.

This is the public research project previously called **Finance Exception Investigator**. The repository URL, Python package and CLI commands remain unchanged.

## Run the initial implementation

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run these commands from this repository. The runtime is pinned to Python 3.12.13; dependencies are pinned in `uv.lock`.

```sh
uv sync --locked
uv run --locked fei reconcile fixtures/development/overdue-partial.bundle.json
uv run --locked pytest
```

The CLI prints JSON. `validate` checks the same input contract; invalid or unsupported input returns exit code 2 with a JSON error on stderr. Successful inspection returns exit code 0.

The CSV importer also runs locally: `uv run --locked fei reconcile fixtures/csv/clean-settled`.

`import` keeps the delivered evidence in a local SQLite file: `uv run --locked fei import fixtures/csv/clean-settled --store evidence.db`. Repeating a delivery adds nothing. Different content under an existing bundle ID is refused with exit code 3, and an unusable store returns exit code 4.

**Initial verification:** 27 behavioral/CLI tests, Ruff checks, and an installed wheel executed outside the checkout. See [completed tasks and next steps](docs/IMPLEMENTATION.md), [the actual verification record](reports/initial-implementation/verification.json) and [captured demo output](reports/initial-implementation/demo-1.json). That record covers the first slice only; the full study remains pending.

**Current checks (26 December 2026):** 43 tests and Ruff checks pass. CI repeats them on every change, tests the installed wheel, and fails if branch coverage drops below 85%.

[Explore the example](#a-concrete-example) · [Architecture](docs/02-architecture.md) · [Evaluation protocol](docs/04-evaluation.md) · [Engineering standards](ENGINEERING.md)

## A concrete example

An invoice, purchase order, payment and ledger entry disagree. A plausible explanation is insufficient: the reviewer needs the exact amounts, record relationships and unresolved gaps.

[Eight synthetic bundles and expected behavior](fixtures/README.md) · [Data contracts](schemas/README.md)

The expected outcomes describe the intended behavior. They are not output from an executed application.

## How the proposed system works

```mermaid
flowchart LR
    A[Orders and invoices] --> C[Deterministic checks]
    B[Payments and ledger] --> C
    C --> D[Exception and amount]
    D --> E[Record-linked explanation]
    E --> F[Human review queue]
```

Separate the correctness of arithmetic and matching from the usefulness of an optional generated explanation. An explanation must never silently invent a missing record.

## What you can inspect today

| Artifact | What it establishes |
|---|---|
| Requirements and architecture | The proposed problem, boundaries and consequential design decisions. |
| Original synthetic scenarios and schemas | Concrete inputs and explicit expected behavior. |
| Evaluation protocol and release criteria | How implementation and claims should be assessed. |
| Source rationale | Which public evidence motivated the design and which conclusions remain hypotheses. |
| [Initial implementation](docs/IMPLEMENTATION.md) | Runnable component code, boundary tests and captured synthetic output. |
| Documentation checks | Whether the supplied JSON, relative links and original SVG assets are structurally valid. |

Eight original synthetic fixture bundles with separate expected outcomes, JSON schemas, requirements and a proposed comparison protocol.

## Technical choices

Python + SQL/SQLite for exact reconciliation and reproducibility. Monetary values use specified decimal/minor-unit rules. Optional AI output remains a labeled proposal.

Python, Go, Rust, SQL, TypeScript and Rails each have appropriate uses. This project follows [documented selection rules](ENGINEERING.md): add a runtime or framework only when requirements, profiling and maintainability justify it.

## What the evaluation must show

Compare three reconciliation strategies. Report detection quality, amount correctness, evidence support, unresolved cases and reviewer burden. The proposed development/held-out corpus is not yet implemented.

The [evaluation protocol](docs/04-evaluation.md) defines the comparison and limitations. No benchmark score, customer impact, novelty claim or independent endorsement is asserted.

## Read the design

| Start with | Then inspect |
|---|---|
| [Problem and requirements](docs/01-product-requirements.md) | [Architecture and boundaries](docs/02-architecture.md) |
| [Public implementation milestones](docs/03-build-plan.md) | [Evaluation protocol](docs/04-evaluation.md) |
| [Definition of done](docs/05-definition-of-done.md) | [Sources and design rationale](docs/06-sources-and-design-rationale.md) |
| [Technical limitations](docs/07-delivery-and-risk.md) | [Publication boundaries](docs/08-publication.md) |

## Check this documentation

From a clone of this repository with Python 3.12 or later:

```sh
python scripts/check_public_docs.py
```

This checks documentation only. Behavioral tests run separately in the **Implementation checks** workflow. The repository's **Documentation integrity** workflow runs the same check on pushes and pull requests.

## Research roadmap

- [x] Define the problem, contracts and illustrative synthetic scenarios.
- [x] Document evaluation methods and consequential failure cases.
- [x] Implement and test the initial offline components documented above.
- [ ] Complete the full offline workflow and baseline required by the release criteria.
- [ ] Complete held-out comparisons and publish actual results, including failures.
- [ ] Seek independent reproduction and review.

## Scope and contribution

See [contribution guidance](CONTRIBUTING.md) for useful review questions. Reports should include a minimal synthetic example and the relevant requirement or evaluation rule. Never submit customer records, credentials or private operational information.

This is a curated research repository. Internal delivery schedules and commercial planning are maintained separately. Public technical methods are deliberately inspectable; public availability does not imply production readiness.

Maintained by [Vishwanath Muthuraman](https://github.com/vishwanathmuthuraman). Source material is cited; citations do not imply endorsement. Original code, documentation and synthetic fixtures are licensed under Apache-2.0; see LICENSE and NOTICE. Third-party material retains its own terms.

## Project records

| File | Use |
|---|---|
| [CITATION.cff](CITATION.cff) | How to cite this software. |
| [CHANGELOG.md](CHANGELOG.md) | Dated history of changes. |
| [SECURITY.md](SECURITY.md) | How to report a vulnerability privately. |
| [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | Expected conduct in issues and pull requests. |

## License

Original repository material is licensed under [Apache-2.0](LICENSE). See [licensing and attribution](docs/09-licensing.md) for scope, third-party material and distribution requirements.
