# Sonoma Political Reader

## Snapshot and reproducibility

The supplied Sebastopol package includes SQLite, a generated HTML reader, a generator and template, workbook and archival importers, CSV control files, SQL layers, review tools, research notes and source documents. There are 666 archived members under `sources/`. Underlying documents can include local paths, nonpublic source references, and personal information in filed materials. The discovery bundle contains a paths-only index for root research documents and source scripts, plus aggregate collection counts. The original ZIP is the private reference copy.

The SQLite snapshot has 79 user tables, 71 views and 10 explicitly named indexes. Read-only `PRAGMA quick_check` returned `ok` and `foreign_key_check` returned zero rows. The base tables include 2,426 entities, 596 filings, 2,584 relationships and 5,431 money records. The independent HTML attachment and the archived HTML expose 72 collections each, with 8,532 detail keys, 10,596 grouping keys and 4,692 archive locator keys. The entity display includes 2,439 rows. The HTML and SQLite represent different projection stages. A later section records byte comparison and the rebuild test.

## Data layers

| Layer | Examples | Function |
|---|---|---|
| Intake | `imports`, `finance_rows`, `research_rows`, `municipal_archives`, `digital_source`, `drive_filing_assets` | Source checksums, as-filed workbook and document data, archival inventory |
| Normalized observations | `entities`, `finance_identities`, `committees`, `filings`, `money_records`, `digital_row`, `drive_receipts` | Stable source keys, versioned observations, amounts and names as filed |
| Evidence and treatments | `evidence`, `additional_evidence`, `relationships`, `expense_links`, amendment and schedule review objects | Citation links, relationships, overlap and accounting treatment |
| Coverage and triage | `workbench_review`, `workbench_review_log`, `queue_recovery_document`, `queue_recovery_action`, `reader_race_gap_audit` | Request status, review history, filing gaps and documented dead ends |
| Search and presentation | `money`, `donors`, `payments`, `connections`, `claim_sources`, reader views and JSON collections | Research views and offline projection |

`build_reader.py` installs views, queries SQLite, composes collections through modules such as `reader_data.py`, `race_reader.py`, `drive_filings.py` and `digital_filings.py`, serializes tables and metadata to JSON, and inserts it into `reader_template.html`. The browser searches the embedded snapshot and resolves evidentiary links. The generator installs or refreshes views before reading. Run it against a disposable copy when checking reproducibility.

`import_sources.py` builds a base database from the expected Atlas, campaign finance and optional influence workbooks. Historical and municipal expansion scripts have edition-specific inputs. Subsequent phase scripts load certified contests, original PDFs or page indexes, electronic exports, Drive receipts and review controls. `add_records.py` handles transactional JSONL updates, with identical replays skipped and conflicting IDs causing rollback per the source guide. Rebuilding HTML from the supplied database and replaying every original extraction from workbook and PDF sources are separate validation tasks.

## What must survive integration

1. **Sources and observations.** Preserve the original statement and amendments, reporting window, authority, form and schedule, page and entry, archived bytes hash, original spelling and review state. The same record may have multiple public and archived copies.
2. **Counting.** Store integer cents. Distinguish cash receipts and payments, in-kind items, accrued obligations, summary-only amounts, notices, and agent or memo detail. D/E and E/G relationships can describe a common expense. Schedule F can describe outstanding or renewed debt. Do not sum observations merely because they have amounts.
3. **Time and scope.** Compare common date windows, measures and committee roles. Preserve the filing date separately from the reported transaction date. Source year, reporting year and election year can differ.
4. **Identity.** Use issuing authority plus stable external ID where available. Preserve source aliases. A matching name or vendor label is candidate evidence for review. Snapshot-scoped identifiers and OBS placeholders require explicit mapping across editions.
5. **Coverage.** Separate confirmed no item, unsearched, missing source, image-only, partial extraction, requested, found and reviewed. Selective city and County coverage and filing boundaries mean an empty query can have multiple interpretations.
6. **Cited relationships.** Store each assertion, locator, scope and review decision. A public payment and a separately recorded official action can be shown side by side with their own citations. Any inference about a relationship goes through review.

## Proposed integration slice

Choose a bounded contest or research issue. Export cited base records, reviewed accounting selections and explicit coverage from a pinned snapshot with a schema version. Include an amendment case, a donor-side overlap, a downstream payment and an unresolved source request. Compare dashboard totals against the SQLite views and the filing originals for the selected scope. Give each imported fact its Sonoma source key and link an export back to the same snapshot hash. Keep an export manifest with row counts and excluded fields. Use the same contract on a second edition before enabling scheduled imports.

Prefer documented imports while evaluating NetFile extracts, clerk archives and submitted records. A private source locator can be stored internally while a public-facing result uses an approved, redacted citation. The maintenance burden is largely completeness and reconciliation. Retain the recovery queue as a product capability.

## Completed rebuild check

After extracting the supplied archive, I copied `sonoma.sqlite` and ran the included generator against that disposable copy. The generated HTML, the original HTML in the ZIP and the separately supplied v5 HTML were all 30,360,088 bytes and shared SHA-256 `737f61c9a76113518296860306ee942d0a90c88d09d021c55dbae15f77e84d8b`. This verifies the shipped database-to-HTML pipeline with its included support files. Replay from the original workbook and acquisition history remains a separate validation.
