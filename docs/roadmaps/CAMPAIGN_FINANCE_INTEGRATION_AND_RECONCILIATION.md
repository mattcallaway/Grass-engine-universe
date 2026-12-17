# Campaign finance integration and reconciliation

## Scope and baseline

Grass Engine Universe owns the searchable, evidence-backed campaign finance view. The [standalone implementation stages](STANDALONE_IMPLEMENTATION_STAGES.md) place the scoped finance import after the first County pilot. Import a pinned **read-only Sonoma Reader snapshot** and preserve the Reader's source keys, reviewed accounting treatments, amendments and coverage. Scheduled County and California acquisition, search for missing filings, manual entry and uploads feed the same evidence and review workflow. Finance records can be followed through committees, candidates and issues, with distinct relationships for candidate-controlled activity, outside support or opposition, and other recorded associations.

The shipped Sonoma Reader SQLite snapshot already rebuilds its HTML byte for byte. The SMART Measure B digital filing intake provides a known control. For the three reporting periods from January 1 through June 30, 2026, the Reader records 45 itemized monetary receipt rows totaling **$221,975**, separately reported unitemized monetary receipts of **$1,125**, and a scoped monetary receipt total of **$223,100**. The imported rows matched 45 existing receipt observations and added no duplicate receipts. Use this as a regression fixture for those three periods and that accounting basis. Treat incomplete supporting files and private working material according to the source's scope. The production data stays in its authorized environment.

## Acquisition and missing records

| Input | Plan |
|---|---|
| Reader snapshot | Record the snapshot hash and export version. Import reviewed records into a staging area, link to existing filing and observation IDs, compare counts and cents against the Reader, then promote reconciled results. Protect the original database and keep a restore point. |
| Sonoma County electronic | Test the official [Sonoma County NetFile portal](https://netfile.com/public/landing/SON/campaign) and a supported public discovery or export path from the VPS. Track filing discovery separately from original PDF and transaction download. Until discovery and acquisition pass the pilot, accept manually downloaded PDFs and structured County exports. City clerk filing coverage is tracked separately. |
| California electronic | Start with the [Secretary of State's published data](https://www.sos.ca.gov/campaign-lobbying/helpful-resources/raw-data-campaign-finance-and-lobbying-activity) and link available official filings. Keep authority and schema versions independent of Sonoma County. Verify the available exports during the [CARS transition](https://www.sos.ca.gov/campaign-lobbying/helpful-resources/cal-access-replacement-system-project-cars-updates/cal-access-replacement-system-cars-go-live-updates) before switching data sources. |
| Paper and scans | Try embedded PDF text first and OCR scanned pages. Save the original, extracted page text, row or region locators, extraction version and field confidence. Suggest filer, form, schedule, period and entries for review. Accept a cited correction, replacement file or manual transcript. |
| Missing record query | Search by filing authority, filer, form, reporting period and revision. Distinguish unsearched, not yet found, export only, original unavailable, paper needed, requested and verified zero. Show last check and how to retry, supply an official link, upload, or enter from the source. Prepare a draft records request for the applicable clerk when needed. |

Use existing worker scheduling and job history. Separate discovery, download, extraction, classification and reconciliation statuses. A failed or partial import remains visible and preserves the last verified result. Topic classification and relevance suggestions can use Policy Trackr’s existing engine. They carry no authority to count a transaction or change a reviewed amount.

## Evidence, duplicate handling and amendments

Use three separate layers.

| Layer | What it records |
|---|---|
| Filing and source observations | Immutable artifacts or recorded source locators, authority, source ID, form, schedule, version, reporting window, filed date, raw amount, transaction date and row or page evidence. |
| Transaction identity and treatment | Links between observations, evidence for a match, suspected overlap, revision relationships, reviewed counting decisions, and a reason for including or excluding each observation from a specific basis. |
| Published calculation | Filer or scope, period, accounting measure, source version set, reviewed included and excluded entries, reported summaries, calculated cents, difference, coverage state and timestamp. |

**Duplicates.** Deduplicate identical bytes by hash at acquisition. An identical filing from two locations keeps both source locators. Cross-format matches take place at the filing and transaction levels using authority-scoped filing IDs, verified version and transaction keys where available. Use schedule, reporting period, dates, counterparties and amounts to suggest ambiguous matches. Similar names, dates or dollar amounts alone do not justify a merge. Filed transaction IDs must be interpreted in their provider and filer scope. Preserve false matches and reversed merges in review history. A Form 497 notice can link to a periodic observation without adding a second receipt once the overlap is established.

**Amendments.** Store originals and subsequent versions. Determine the affected period, schedules and items before applying a supersession. Preserve treatment for unaffected schedules. If scope is ambiguous, route to review and show the open issue on any affected total. Changes are reproducible by calculation version, including the filing versions, rules and decisions that generated a prior published total. Imports and review updates are auditable and replayable.

**Counting basis.** Use integer cents. Distinguish itemized and unitemized receipts, payments, obligations, in-kind activity, and independent spending. Compare and aggregate only compatible measures and nonoverlapping periods. Keep transaction dates and reporting windows separate. Avoid treating a year-to-date summary as a new period flow. Show verified zero as a sourced result. Missing filings, missing amounts, and pending OCR remain coverage or review states.

## OCR review and reconciliation

Compare reconstructed values with the comparable as-filed schedule or statement summary. Record the reported and computed values separately. Preserve OCR readings and human corrections with the original locator. Match form and revision, verify signs, columns, wrapped rows and cent precision. An ambiguous amount, unresolved mismatch or missing necessary page stays outside verified totals until reviewed. Manual review can accept individual rows or reconcile a complete schedule. Any published partial number identifies its scope and outstanding gaps.

## Explain This Total

From any displayed amount, open a view with the measure, filer or committee scope, reporting window, calculation date, filing versions, counted rows, unitemized amounts, excluded matches and reasons, and any open or unavailable records. Show the as-filed reported amount, reconstructed amount and unexplained difference where comparable. Link each supporting amount to its exact page, line or row. Let a reviewer inspect the active calculation, compare it with a prior version, and open a recovery or review task for a gap. Present **verified**, **partial**, or **under review** prominently. A corrected or amended number retains the prior published explanation.

## Pilot acceptance

| Check | Pass condition |
|---|---|
| Baseline and replay | Reproduce the scoped SMART Measure B control to the cent. Import one original again and acquire a second representation. The total and counted entries remain stable, with the additional evidence link retained. |
| Duplicate and overlapping notice | Test an official duplicate and a 497/periodic overlap. Count a verified overlap once. A deliberately similar legitimate second receipt remains distinct, and an ambiguous match is reviewable. |
| Amendment | Test an amendment that changes a specific reporting period or schedule. Verify only its applicable data changes. Compare the breakdown before and after, with both sets of evidence available. |
| OCR and manual recovery | Upload a scanned filing with a deliberately ambiguous amount. Show the discrepancy or missing value, enter a cited correction, and confirm only reviewed values contribute to verified totals. Recover a failed acquisition with a manual upload. |
| Explain This Total | A second reviewer can start from the displayed number, identify its basis and filing versions, open the precise sources, and reproduce it to the cent. Confirm that a known gap or unreconciled difference appears in the explanation. |

The County and state acquisition routes, filing coverage and OCR exception rate need live pilot evidence. These are acceptance checkpoints for proposed implementation.
