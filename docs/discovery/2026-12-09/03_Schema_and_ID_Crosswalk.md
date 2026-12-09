# 03 — Source-to-target schema, ID crosswalk, ownership and provenance

Field-level rows (source column, namespace, target, unit, transform, owner, locator, uniqueness, absent/ambiguous rule) are in **[field_crosswalk.tsv](field_crosswalk.tsv)**. This document gives the inventory, the proposed target, the hard conflicts, the SMART trace and the private-data boundary.

## 1. Inventory of actual stores

### 1.1 Policy Trackr (`DATA_DIR`, VPS path `/srv/policy-trackr/data` per `deploy_tracker_vps.sh:83`)

| Store | Owner (writer) | Schema version | Tables / keys | Indexes that matter |
|---|---|---|---|---|
| `bills.db` | `CorpusManager` (refresh/bootstrap; `get_bill_text` also writes `bill_texts`, `bills.latest_doc_*`) | `PRAGMA user_version` 1 + `sync_meta.schema_version='1'` (`corpus_manager.py:409-413`) | `sessions(session_id PK)`, `bills(bill_id PK, session_id FK)`, `bill_texts(doc_id PK, bill_id FK)`, `bill_calendar_snapshots(bill_id PK)`, `bill_calendar_attempts`, `keyword_matches(bill_id,keyword)`, `roll_calls(roll_call_id PK, bill_id FK)`, `legislator_votes(roll_call_id,people_id)`, `people(people_id PK)`, `people_mapping(people_id PK)`, `sync_meta` | bills: jurisdiction, number, status, session, two paging indexes, status day. **None on `roll_calls(bill_id)` or `legislator_votes(people_id)`** (AUD-0021) |
| `jobs.db` | `JobManager` | user_version 1 | `system_jobs(job_id PK)` + queue columns | `idx_system_jobs_queue(status, queued_at)` |
| `staff.db` | `StaffManager` | user_version 1 | `legislators`, `legislator_staff`, `legislator_issue_assignments`, `committee_staff`, `legislator_roster_identity`, `office_staff_identity`, `staff_roster_snapshots`, `staff_assignment_history`, **`member_service_terms(profile_key, record_key)`**, `staff_import_jobs`, `unmatched_staff_rows` | — |
| `civic_tags.db` | `rebuild_civic_index` | none | `learned(phrase)`, `assignments(tag, bill_id)`, `metadata` | PKs only |
| `legiscan_quota.db` | `LegiScanQuota` | — | `quota_policy`, `quota_usage`, `quota_provider_usage`, `quota_pauses` | — |
| `<user dir>/*.json` + `.bill-workspace.sqlite3` | user session via `bill_workspace` | none | `workspace(filename PK, payload, imported_payload)` mirroring `tracked_bills.json`, `bill_notes.json`, `saved_topics.json`, `review_queue.json`; `saved_views.json` written directly | — |
| `users.json` (+ `.lock.sqlite3`, `.login.sqlite3`) | `auth.py` | — | accounts, roles (`admin`/`user`), guest mode | — |
| PostgreSQL (optional) | `notifications.py` | — | `notification_preferences`, `notification_bill_status(owner, bill_id)`, `notification_outbox` | Disabled in production per `CURRENT_STATUS.md:24` |

### 1.2 Sonoma Reader (`sonoma.sqlite`, pinned hash in 01 §5)

79 tables / 71 views / `user_version 0`. Layering from the release (`02_Sonoma_Reader.md` verified against the file):

| Layer | Tables (row counts) | Key namespaces |
|---|---|---|
| Intake | `imports` (4: atlas, finance, influence, `SON-2026-export`), `finance_rows`, `research_rows`, `digital_source` (23), `digital_locator` (11,702), `municipal_archives`, `drive_filing_assets` | sha256 of source files; `row_key` (`SON-<tab>:<row>`, `SON-REG-<id>`, legacy) |
| Observations | `entities` (2,426), `finance_identities` (1,491), `committees` (71), `filings` (596), `money_records` (5,431), `digital_row` (11,488), `digital_registry` (40), `drive_receipts` (2,287), historical/measure tables | `ENT-`, `SON-`, `OBS-`, `SR26-` entity IDs; `SON-FILING-<hash>`; `DIGITAL:<sha>`; `fppc_id`; NetFile filing IDs |
| Evidence and treatments | `evidence` (4,424), `additional_evidence`, `relationships` (2,584), `expense_links`, `audit_amendment_review`, `measure_j_batch5_decisions`, `reader_measure_j_schedule_review` | `evidence_id`, `edge_id`, `link_id` |
| Coverage and triage | `workbench_review` (8) + `_log`, `queue_recovery_document` (49), `queue_recovery_action`, `race_coverage` (6), `reader_race_gap_audit` (view) | `review_id`, `race_id` |
| Presentation | 71 views incl. `money`, `reader_money`, `reader_funding_network`, `reader_digital_*`, `reader_smart_*` | — |

`money_records.count_status` holds **61 distinct free-text values** mixing reviewed treatments ("Include", "Excluded – already in 460", "Superseded reporting version") and research notes. `finance_identities.review_status` values are all "Provisional … name match". Entity identity across editions is snapshot-scoped.

### 1.3 CivicData (`voter_data.db` beside `main.py`)

`files(id, filename=full local path, state, county, import_date)`, `voters(id AUTOINCREMENT, file_id, mapped name/address/demographic columns, districts JSON, phones JSON, voting_history JSON, custom_data JSON, raw_data JSON)`, `voters_fts` (external-content FTS5 on name/address/city/zip with triggers), `tags`, `voter_tags`, `lists`, `list_voters`. **No source voter-ID column, no file hash, no uniqueness**; WAL; ad-hoc `_migrate_schema` adds columns with no version.

## 2. Collisions, incompatible keys, assumed FKs, period differences

| Issue | Detail | Required handling |
|---|---|---|
| **`municipal_documents` / `municipal_money` / `municipal_pages`** (Sonoma) | These are **municipal campaign-finance filings**, not meeting documents. The proposed municipal meeting tables would collide by name and meaning. | Do not reuse these names. Target uses `documents`/`document_versions` with `role`; Sonoma tables map to finance `filing_versions`. |
| `evidence` | Sonoma `evidence` = workbook-row citations; plan's `evidence_spans` = page/item spans in immutable versions | Target: `evidence_locators` (generic) with `kind ∈ {page_span, html_row, workbook_row, export_row, transcript_time}` |
| `people` vs persons | `bills.db.people` = LegiScan provider persons, overwritten in place; Sonoma `entities` = mixed people/orgs per snapshot | Target `subjects` (internal) + `source_identities` (provider keys) + `identity_links` (reviewed) |
| `committees` | Sonoma = campaign committees (FPPC); Policy Trackr `bills.committee` = legislative committee text; `staff.db.committee_staff` = legislative committee staff | Target names: `finance_committees`, `legislative_committees` (later) |
| `rosters` | Sonoma = committee roster/listing evidence; plan = elected roster | Target `office_seats` + `officeholder_terms` |
| `roles` | Sonoma browse roles ("Reported donor") | Not an office role; do not map to terms |
| `filings` | Sonoma finance filings only | `filing_versions` |
| `relationships` vs `record_links` | Sonoma predicates mix relation and treatment (`E / WEB / Include`) | Split into `record_links` (relation) + `counting_treatments` |
| `sessions` | LegiScan session vs app session | `bills_ref.session_native_key` |
| `system_jobs` | Only job table; Sonoma has none; staff has `staff_import_jobs` | Extend `system_jobs`; do not create a second queue |
| Integer vs text IDs | LegiScan IDs are INTEGER; civic index PK uses INTEGER `bill_id`; everything new is provider-namespaced TEXT | `source_records(provider, kind, native_key TEXT)`; never cast a municipal key into `bill_id` |
| Assumed FKs | `bills.session_id`, `roll_calls.bill_id`, `legislator_votes.roll_call_id` declared FK with `PRAGMA foreign_keys=ON` on corpus connections; `civic_tags.assignments.bill_id` has no FK (separate file); Sonoma FKs declared on 55 tables, 0 violations; CivicData FKs declared but `foreign_keys` pragma never enabled | Cross-store links (register.db → bills.db) cannot be SQLite FKs. Add a scheduled integrity check that every `source_records(provider='legiscan')` row resolves in `bills.db`. |
| Dates/times | `system_jobs` stores **naive UTC ISO** (`job_manager.py:79`); `bills.status_date` source date text; hearing times have no TZ (`hearing_calendar.py:103`); Sonoma dates ISO text; Legistar meeting times are local | Store `event_date` (local date), `event_time_local`, `tz='America/Los_Angeles'`, and `retrieved_at` UTC separately |
| Periods | Finance: reporting window (`period_start/end`) ≠ transaction date ≠ filing date ≠ election date; Form 497 notices sit inside periodic windows; YTD/cumulative columns (`Amount_B`) are not period flows | Keep all four dates; a total is always scoped by (filer, measure, period set, filing versions) |
| Derived vs authoritative | Derived: `bills.history` (flattened), `bills.last_action`, `civic_tags.db`, every Sonoma `reader_*` view, `people_mapping` auto states, CivicData `address` (concatenated `address_part`s), `voting_history` keys (parsed from column names) | Never treat derived fields as source evidence; keep original row/JSON where available |

## 3. Proposed shared target (first build)

**Placement decision to confirm (Q-S1):** a new SQLite file `DATA_DIR/register.db`, owned by new register/municipal code, migrated with the existing `sqlite_schema.migrate_schema` pattern. `bills.db`, `jobs.db` (except the lane columns), `staff.db` and `civic_tags.db` stay as they are. Rationale: no migration of the production corpus, independent backup/rollback (removing `register.db` restores today's behavior), and no write contention with refresh. Cost: cross-file references are validated by job, not FK. PostgreSQL (suggested in `05_VPS_and_Local_Model.md`) stays deferred until contention is measured.

```mermaid
erDiagram
  sources ||--o{ source_records : registers
  source_records ||--o{ retrievals : fetched_by
  source_records ||--o{ source_aliases : alias
  documents ||--o{ document_versions : versions
  document_versions ||--o{ evidence_locators : cited_by
  source_records ||--o{ documents : publishes
  bodies ||--o{ meetings : holds
  meetings ||--o{ agenda_items : lists
  agenda_items ||--o{ motions : decided_by
  motions ||--o{ vote_events : recorded_as
  vote_events ||--o{ member_votes : includes
  public_actions }o--|| source_records : native_record
  public_actions ||--o{ action_evidence : supported_by
  public_actions ||--o{ issue_memberships : classified_into
  issues ||--o{ issue_memberships : contains
  classifications }o--|| taxonomy_versions : uses
  classifications ||--o{ review_decisions : reviewed_by
  record_links ||--o{ link_evidence : evidenced_by
  subjects ||--o{ source_identities : known_as
  source_identities ||--o{ identity_links : linked_by
  subjects ||--o{ officeholder_terms : serves
  office_seats ||--o{ officeholder_terms : filled_by
  bodies ||--o{ office_seats : has
  coverage_records }o--|| sources : about
```

| Table | Natural key / uniqueness | Writer | Notes |
|---|---|---|---|
| `sources` | `source_id` (e.g. `legistar:sonoma-county:calendar`) | admin/registry | landing URL, adapter, allowed endpoints, cadence, tz, owner, last success per stage |
| `source_records` | `UNIQUE(provider, tenant, kind, native_key)` | adapters / projector | One row per source-native thing (bill, roll call, event, matter, filing, upload) |
| `source_aliases` | `UNIQUE(alias_type, value)` | adapters | Granicus event/clip, iCal ID, LEGID, GUIDs |
| `retrievals` | `retrieval_id`; per attempt | acquisition job | request/resolved URL, status, media type, bytes, hash, retrieved_at, failure class |
| `documents` / `document_versions` | `UNIQUE(document_id, sha256)` | acquisition job / upload | content-addressed bytes in `DATA_DIR/evidence/sha256/aa/bb/<hash>`; role; acquisition = scheduled/manual |
| `evidence_locators` | `UNIQUE(document_version_id, kind, locator)` | extraction job / manual entry | page, printed label, item id, html row, workbook row, transcript time; extractor version |
| `bodies`, `meetings`, `agenda_items`, `motions`, `vote_events`, `member_votes` | per field_crosswalk | municipal jobs / manual entry | scheduled vs actual date; status history; consent scope on `vote_events` |
| `public_actions` | `action_id` stable; `UNIQUE(source_record_id, action_kind, action_version_key)` | projector (legislative), municipal normalizer, manual | level, jurisdiction, body, kind, source status, display status, event date, `native_ref` |
| `issues`, `issue_memberships` | membership `UNIQUE(issue_id, action_id)` with state | classifier + reviewers | state ∈ suggested/accepted/rejected/locked; separate from links |
| `taxonomy_versions`, `classifications`, `review_decisions` | classification `UNIQUE(target_type, target_id, target_version, label_id, method, config_version)` | classifier jobs / reviewers | Topic Inbox rule hash and civic dictionary version are `config_version` |
| `record_links`, `link_evidence` | `UNIQUE(predicate, from_id, to_id)` active | reviewer / extractor | `agenda_item_cites_bill`, `resolution_takes_position_on_bill`; state candidate/verified/rejected |
| `subjects`, `source_identities`, `identity_links` | link `UNIQUE(source_identity_id, subject_id)` | identity reviewer | name match ⇒ `candidate` only |
| `office_seats`, `officeholder_terms` | term `UNIQUE(subject_id, seat_id, start_date, source_record_id)` | roster maintainer | accession method, precision, status (serving/incoming/vacant/needs-verification) |
| `coverage_records` | `UNIQUE(scope_type, scope_id, record_class, period)` | jobs + reviewers | states from fallback plan; last check; next retry; reason |
| finance (stage 4): `finance_committees`, `filing_versions`, `transaction_observations`, `transaction_matches`, `counting_treatments`, `calculations`, `calculation_rows` | see TSV | finance importer + reviewer | integer cents; calculation stores version set |

## 4. Concept crosswalk summary

| Concept | Policy Trackr | Sonoma | CivicData | Municipal (new) | Target |
|---|---|---|---|---|---|
| Person | `people.people_id` (LegiScan, latest attrs only); staff `legislators.legislator_id` | `entities.entity_id` (snapshot), `finance_identities` | `voters.id` (private, unstable) | Legistar `PersonDetail` ID | `subjects` + `source_identities` + reviewed `identity_links` |
| Elected office / seat | implicit (`people.chamber/district`) | `reader_races.kind`, contests | — | body roster pages | `office_seats` (new) |
| Dated term | `member_service_terms` (CA/US, precision, source URL) | — (candidacies only) | — | swearing-in/appointment records | `officeholder_terms` (new; seeded from `member_service_terms`) |
| Jurisdiction / body | `bills.jurisdiction` CA/US; chambers | `reader_races.jurisdiction` text | `files.county` | Legistar body filter, tenant | `jurisdictions`, `bodies` |
| Bill | `bills` | — | — | cited by agenda text | `source_records(legiscan:bill)` + `public_actions` |
| Bill version | `bill_texts` / `latest_doc_id` (partial) | — | — | — | `document_versions(provider=legiscan)` from cache only |
| Legislative vote | `roll_calls` + `legislator_votes` | — | — | — | `vote_events` + `member_votes` (projected, read-only) |
| Meeting / item / motion / named vote | — | — | — | Legistar/Granicus/CivicEngage/manual | new tables |
| Committee / filing / amendment / transaction / treatment | — | `committees`, `filings`, `digital_*`, `money_records`, `count_status`, schedule decisions | — | — | finance family (stage 4) |
| Evidence span | bill URL, roll-call URL only | workbook row, PDF page/entry, export row | — | page, HTML row, history row | `evidence_locators` |
| Issue membership | private Topic Inbox (JSON), civic tags (derived) | — | — | — | `issue_memberships` + `classifications` |
| Cross-reference | — | `relationships` (finance) | — | explicit bill citations | `record_links` + `link_evidence` |
| Coverage gap | calendar attempts, quota pauses | `race_coverage`, `queue_recovery_*`, gap audit | — | fetch/extraction failures | `coverage_records` |
| Ingestion job | `system_jobs` | build scripts (manual) | — | — | `system_jobs` + `job_units` |

## 5. Sonoma reconciliation trace — SMART Measure B (FPPC 1482098)

Traced read-only against the pinned snapshot ([probes/smart_trace.py](probes/smart_trace.py)):

```mermaid
flowchart TD
  A["efile_SON_2026.xlsx (imports: SON-2026-export)"] --> B["finance_rows row_key 'SON-A-Contributions:n' · fields_json.Tran_ID, Tran_Amt1"]
  B --> C["money_records schedule A, count_status 'As filed · reconcile before totaling' · 15 + 25 + 5 = 45 rows"]
  C --> D["reader_money → reader_funding_network"]
  D --> E["reader_smart_receipt_sources (race_id smart-2026-measure-b) · 45 rows, 9 distinct committee donor IDs"]
  E --> F["reader_smart_receipt_controls: itemized sum vs Summary Line_Item 1 Amount_A · difference_cents = unitemized"]
  F --> G["reader_smart_export_reconciliation: raw Tran_Amt1 re-sum, 0 amount mismatches, 0 date exceptions · verification = 'Original Schedule A not verified; public search and export checked'"]
  H["Etc Digital Filings.zip → SON_ALL_All_Transactions (21).xlsx"] --> I["digital_row Summary lines A1/A2/A3 + A-Contributions rows"]
  I --> J["reader_digital_a_controls: check_status 'Schedule itemization reconciled to export'"]
  G --> K["reader_smart_digital_tieout: unexplained = reported − observed − unitemized = 0"]
  J --> K
  K --> L["Collection 'SMART digital reconciliation' (digital_filings.py:150-156) → Reader HTML"]
```

| Period | Filed | `filing_key` | Itemized rows | Itemized ¢ | Unitemized ¢ (line 2) | Total ¢ (line 3) | Unexplained | Export rows (Summary lines 1–3) |
|---|---|---|---:|---:|---:|---:|---:|---|
| 2026-01-01 → 04-18 | 2026-04-23 | `SON-FILING-6160ce…` | 15 | 17,405,000 | 28,000 | 17,433,000 | 0 | 117–119 |
| 2026-04-19 → 05-16 | 2026-05-21 | `SON-FILING-05b4c6…` | 25 | 1,492,500 | 78,500 | 1,571,000 | 0 | 70–72 |
| 2026-05-17 → 06-30 | 2026-08-03 | `SON-FILING-ffa66f…` | 5 | 3,300,000 | 6,000 | 3,306,000 | 0 | 23–25 |
| **Total** | | | **45** | **22,197,500** ($221,975) | **112,500** ($1,125) | **22,310,000** ($223,100) | **0** | cumulative check 0 |

Reproduces the ROADMAP 4a control exactly. Additional findings from the same scope:

- **Two representations, one set of receipts.** All 45 digital A rows match existing Money rows by exact filed key (`reader_digital_entries.money_id`), and `reader_digital_new_network` admits **0** of them. This is the existing replay/duplicate rule to preserve.
- **Unlinked notices.** 14 Form 497 P1 notices (\$63,500 total, 2026-03-05 → 06-01) for this committee have **no** exact link (`reader_digital_related_entries` requires identical `Tran_ID`). 13 have exactly one Schedule A candidate on amount + date + filed name; 1 has none ([probes/smart_notices.py](probes/smart_notices.py)). They do not enter the control (correct), but Explain This Total must list them as "excluded — overlap not yet reviewed", and checkpoint 4b has a ready fixture.
- **Original PDFs not verified** for any of the three periods (`target_form_460_lookup.verification`).
- **Bespoke SQL.** The SMART views hard-code `fppc_id='1482098'` and `Elect_Date='2026-06-02'` (`race_cycles.sql:68,83-85`; `digital_filings.sql:159`). The rules are reusable; the views are a per-case oracle, not an engine.

### Finance rules to carry over (from code, not prose)

| Rule | Source | Target |
|---|---|---|
| Integer cents everywhere; `Decimal` → cents at import | `digital_filings.py:29-30` | `transaction_observations.amount_cents` |
| Content-addressed observation IDs; one locator row per worksheet row; identical rows share an ID | `digital_filings.py:74-94` | idempotent import key |
| Exact filed-key match (filer, schedule, period, filed date, version, transaction ID, amount, date) ⇒ same observation; >1 candidate ⇒ review | `digital_filings.sql:80-111` | `transaction_matches(basis='filed_key')` |
| Memo X/Y excluded; D vs E, G vs E, F incurred, I separate from contributions, loans separate, notices may repeat periodic | `digital_filings.sql:96-108` | `counting_treatments` enum |
| Period with >1 version ⇒ amendment scope unresolved, excluded from new additions | `:107`, `:141-144` | amendment review gate |
| Schedule control: itemized + unitemized = line 3; itemized = observed sum | `:54-75` | `calculation_controls` |
| Reviewed per-schedule amendment decisions (`verified`/`unresolved`/`unindexed`/`carry-forward`) | `READER_RELEASE.md:58`, `reader_measure_j_schedule_review` | `amendment_decisions` |
| Replay of identical JSONL skipped; conflicting IDs roll back; citation required for relationships | `add_records.py:18-26` | manual entry API |
| Address, ZIP, phone, check number columns dropped at import | `digital_filings.py:67` | field allowlist for public finance |

### What "Explain This Total" needs from the source

| Element | Available in snapshot? |
|---|---|
| Measure and basis (Schedule A monetary, itemized + unitemized) | Yes (control views) |
| Filer scope and period set | Yes |
| Filing versions used (and superseded ones) | Yes (`filing_key`, `version`, `reader_digital_periods.versions`) |
| Counted rows with exact locator | Yes (export tab + row; PDF page absent for county export rows) |
| Unitemized amount as filed | Yes (Summary line 2 row number) |
| Excluded rows with reason | Partial — reason is free-text `count_status`; notices are not linked |
| As-filed reported vs computed difference | Yes (`difference_cents`, `unexplained`) |
| Verification level (export vs original page) | Yes (`verification` text) — must be shown |
| Open gaps / pending documents | Yes (`queue_recovery_*`, download queue CSV) but not keyed to the control |
| Prior calculation version | **No** — snapshot holds one state; history must start at import (calculation table) |

**Duplicates, overlaps, amendments, OCR, exclusions:** identical bytes dedupe by hash and keep both locators (Drive vs registry copies already modeled in `drive_filing_locators`); cross-representation duplicates via filed key; 497/periodic overlap via reviewed `transaction_matches`; amendments change only reviewed schedules (Measure J pattern); OCR values (`drive_receipts`, `municipal_money`) carry page/slot locators but no confidence column — OCR-derived rows enter as `review_pending` until a reviewer accepts them; exclusions keep the original row and a treatment row, never deletion.

## 6. CivicData private boundary

Owner decision: private, password-protected app with authorized access. Two options the code can support:

| | **Option A — keep desktop/local store** | **Option B — authenticated private integration** |
|---|---|---|
| Data location | `voter_data.db` on the authorized workstation (`main.py:9`, beside the code — move to an OS app-data path) | Separate private DB on a host the owner controls (not `register.db`, not the public evidence store), reachable only through an authenticated service |
| Reuse | Importer, FTS schema, search, detail, lists — as is (after fixes below) | Same core modules wrapped behind an HTTP/Streamlit page; the pywebview bridge is replaced |
| Auth today | None (single local user, OS login only) | Policy Trackr's `auth.py` (bcrypt, roles admin/user, guest mode) exists but **open sign-up with first-user admin (AUD-0006)** and guests share server resources (AUD-0009) — must be fixed before any voter data is reachable |
| Link to public register | Public evidence IDs flow down (read-only export); no voter data goes up (Expanded plan §5) | Match decisions could live in the private DB, keyed to public evidence IDs; public side never stores voter fields |
| Main risks | Local backups/logs hold raw rows; Google Fonts request from the window (`web/index.html:7-8`); devtools on when not frozen | SQL built from client keys (`api.py:74-77, 85-87, 274`) becomes injectable; `get_voter_detail` returns `raw_data`; exports unbounded; network exposure; canvass branch posts addresses to the US Census geocoder (`feature/canvass-map: core/geocoder.py`) |

**Where authorization must be enforced (either option, mandatory for B):**

| Surface | Today | Required |
|---|---|---|
| Reads (`search_voters`, `count_voters`, `get_voter_detail`) | Any caller of the bridge | Role check per call; field allowlist (no `raw_data`, phones by role); row-level scope by county/file if multiple teams |
| Search | FTS `MATCH` with user string + `*` (`api.py:50-51`); unvalidated JSON-path keys | Parameterize; whitelist district keys from a stored list; rate-limit |
| Exports | None in main (lists only); Policy Trackr search export unbounded (AUD-0023) | Explicit export permission, row cap, audit log entry with requester and filter, watermark |
| Imports / delete | `start_import`, `delete_file`, `bulk_update_custom_data` unrestricted | Admin only; hash and record each import; soft-delete with audit |
| Background jobs | None | Any match/geocode job runs in the private environment only; payload holds IDs, not voter fields; no external geocoder without explicit approval |
| Logs | `print` of file paths and JSON errors (`importer.py:19`, `api.py:151`); `traceback.print_exc` | Structured logs without values; never log query strings containing names; same retention as the data |
| Model inputs | n/a | Zero voter fields in shared model prompts (Expanded plan §6 stage 5) |
| Backups | Unmanaged local file | Encrypted, access-controlled, same classification as source |

Synthetic probe evidence: two same-name synthetic voters both match a name search, and the source voter ID exists only in `raw_data`, so the app cannot establish identity by name and cannot deduplicate across imports without a schema change.

## 7. How records survive migration or replay

| Must survive | Mechanism |
|---|---|
| Original legislative records | `bills.db` unchanged; the register stores references plus a dated snapshot of the displayed fields (`source_records.content_version = change_hash`). A refresh that overwrites `bills` creates a new action version instead of mutating a cited one. |
| Original municipal bytes | Content-addressed files; `document_versions` immutable; same-URL replacement adds a version |
| Reviewed classifications | `classifications` are versioned by target version and config; `review_decisions` append-only; locks block automatic replacement; civic index rebuilds never touch them |
| Finance history | Snapshot hash stored on every imported row; `calculations` store version set + rule version; amendments add rows and decisions, never update amounts |
| Earlier citations | `evidence_locators` point to a `document_version_id`; superseding versions add `supersedes` links and flag affected memberships for review |
| Private notes / watches | Remain in user workspaces; new target keys are additive strings; bare-digit legacy keys keep meaning "LegiScan bill" |

**Missing vs zero vs negative:** a `member_votes` row exists only when a source names the person and response; "no row" + `vote_events.named_votes_status ∈ {unavailable, not_published, not_taken, pending_minutes}` is shown as such. A recorded "No"/"Nay" is a value. A finance total of 0 is shown only when a reviewed source states zero (e.g. FPPC 1454629's 2026-10-23 period, where `reader_digital_a_controls.total = 0` is asserted by `verify_digital_filings.py:34-35`); a missing filing is a `coverage_records` gap and the total is withheld or labeled partial.
