# 02 — Caller/callee map and function contracts for the integration seams

All references are `legiscan_private@fcd557a` unless prefixed. Line numbers are from the current checkout. "Verified" means read in source and, where marked, exercised by an existing test or the discovery probe. "Inferred" means read in source but not executed.

## 1. Entry points

```mermaid
flowchart TD
  UI["Streamlit script rerun · legiscan_git_sync_update_8_7.py"] --> CM["get_corpus_manager() :985 · CorpusManager(DATA_DIR/bills.db)"]
  UI --> JM["get_job_manager() :971 · JobManager(DATA_DIR/jobs.db)"]
  UI --> WS["bill_workspace.read/update_workspace · per-user JSON + .bill-workspace.sqlite3"]
  UI --> CI["civic_index.learned_civic_phrases / indexed_civic_bills · DATA_DIR/civic_tags.db (read-only URI)"]
  CLI["cli.py --task …"] --> W["worker :90-98 · execute_next_job loop"]
  CLI --> SR["scheduled-refresh :82-88 · scheduled_current_refresh (inline)"]
  CLI --> CT["civic-tags :43-54 · rebuild_civic_index"]
  TIMER["systemd timer (README:263-288) · Mon–Fri 07:00 PT"] --> SR
  W --> EX["job_runner._execute_claimed_job :221-277"]
  SR --> SYNC["_sync_current_session :134-154"]
  EX --> SYNC
  EX --> CAL["run_calendar_refresh :193-210"]
  EX --> RES["run_rescan_job :90-118 → legiscanner.run_scan · then sync_github_repo.sync_with_remote"]
  SYNC --> BOOT["run_bootstrap_job :36-64"]
  SYNC --> REF["run_refresh_job :66-88"]
  BOOT --> CMB["CorpusManager.bootstrap_session :549"]
  REF --> CMR["CorpusManager.refresh_session :934-1076"]
  BOOT --> RCI["_refresh_civic_tags :16-27 → rebuild_civic_index"]
  REF --> RCI
  CMB --> API["_api_get :421 / _download_dataset_zip :625 · → request_budget.admit_legiscan_request :77"]
  CMR --> API
```

All active LegiScan network calls pass `request_budget.admit_legiscan_request` (`corpus_manager.py:426`, `:629`; `legiscanner.py:94`, `:125`). The only bypass is dead code (`legiscan_comprehensive_tracker.py:55,66`). This is the single seam to assert "zero LegiScan calls".

## 2. Integration-seam call chains

### 2.1 Corpus read (dashboard, All Bills, Civic Tags, Topic Inbox)

```mermaid
flowchart LR
  AB["All Bills :1998-2068"] --> SB["CorpusManager.search_bills :1376"]
  TI["Topic Inbox :2212-2320"] --> FTM["find_topic_matches :1811-1831"]
  DR["Daily Review :2116-2127"] --> FTM
  FTM --> SB
  FTM --> TMR["bill_research.topic_match_reason :192-211"]
  CTP["Civic Tags page :2176-2209"] --> ICB["civic_index.indexed_civic_bills :101"] --> SB
  SB --> RBP["render_bill_page :1750-1808"]
  RBP --> SCT["civic_tags.suggest_civic_topics :73 (live, per row)"]
  RBP --> PTT["bill_research.personal_topic_tags :214"]
  RBP --> CARD["_render_bill_card :606"] --> TXT["_show_bill_text_modal :493 → get_bill_versions :1961 / get_bill_text :1988"]
  TXT -. "may call getBill / getBillText" .-> API2["_api_get"]
```

### 2.2 Tag and topic persistence

```mermaid
flowchart LR
  NewTopic["Topic Inbox form :2217-2245"] --> UW["bill_workspace.update_workspace :55-67 · saved_topics.json key=name.casefold()"]
  MarkSeen["Mark reviewed :2273-2285"] --> UW
  UpdRule["Update rules :2294-2312"] --> UPT["update_personal_topic :222 (resets seen)"] --> UW
  RevItem["update_review_item :1848-1881"] -->|Topic match| UW
  RevItem -->|Bill changed| UBN["update_bill_note :108-141 (append-only decision_history)"]
  Refresh["run_refresh_job / run_bootstrap_job"] --> RCI2["rebuild_civic_index :19-78 · DELETE FROM assignments; re-insert"]
```

### 2.3 Queue claim / heartbeat / retry

```mermaid
sequenceDiagram
  participant UI as Streamlit (:1513-1521, tracker_dashboard:100, tracker_pages:275-281)
  participant JM as JobManager (jobs.db)
  participant W as cli.py worker
  participant R as job_runner
  UI->>JM: enqueue_job(type ∈ CORPUS_JOB_TYPES, jur, scope, payload)  [dedupe on type+jur+scope+payload]
  W->>JM: worker_ownership() BEGIN IMMEDIATE on jobs.db.worker-lock (one process)
  W->>JM: claim_next_job(): _recover_interrupted; return None if any corpus job RUNNING
  JM-->>W: job (status RUNNING, heartbeat_at=now)
  W->>R: _execute_claimed_job dispatch by job_type
  loop every 20 s
    R->>JM: heartbeat(job_id) → False ⇒ lost_claim
  end
  R->>JM: finish_job(status) only WHERE status='RUNNING'
  Note over JM: lease expiry 5 min ⇒ INTERRUPTED; re-queued once (MAX_QUEUE_ATTEMPTS=2)
```

### 2.4 Sonoma Reader report path (pinned snapshot)

```mermaid
flowchart LR
  ZIP["Etc Digital Filings.zip (sources/Digital_Filings)"] --> IMP["digital_filings.import_digital :51-111"]
  IMP --> DR["digital_source / digital_row / digital_locator / digital_registry"]
  XLSX["efile_SON_2026.xlsx (imports.source='SON-2026-export')"] --> FR["finance_rows / filings / money_records (row_key 'SON-…')"]
  FR --> RM["view reader_money"] --> RFN["view reader_funding_network"]
  RFN --> RSS["reader_smart_receipt_sources (race_cycles.sql:52-68)"]
  RSS --> RSC["reader_smart_receipt_controls (race_cycles.sql:70-90)"]
  RSC --> RSER["reader_smart_export_reconciliation (targeted_filing_review.sql:7-22)"]
  DR --> RDP["reader_digital_periods (digital_filings.sql:28-34)"] --> RDSC["reader_digital_schedule_controls (:54-75)"] --> RDAC["reader_digital_a_controls (:77-78)"]
  RSER --> TIE["reader_smart_digital_tieout (:154-167)"]
  RDAC --> TIE
  TIE --> COLL["digital_filings.add_digital → collection 'SMART digital reconciliation' (digital_filings.py:150-156)"]
  COLL --> BR["build_reader.build :17-74 → Sonoma_Reader.html"]
```

### 2.5 CivicData desktop bridge

```mermaid
flowchart LR
  JS["web/app.js (pywebview.api.*)"] -->|":117"| SF["AppAPI.select_file :24-34 (native dialog)"]
  JS -->|":178"| SI["start_import :36-40"] --> IF["Importer.import_file :22-163 (one transaction)"]
  JS -->|":550,553"| CV["count_voters :188 / search_voters :112-135"] --> BFC["_build_filter_conditions :45-107"]
  JS -->|":614"| GVD["get_voter_detail :140-157 (returns raw_data)"]
  JS -->|":72,100"| ST["get_stats :283 / delete_file :289-315"]
  JS -->|":746,753"| LS["create_list :321 / get_lists :336"]
  JS -->|":263-441"| TG["tag methods :206-265"]
  IF --> DB[("voter_data.db beside main.py (main.py:9)")]
  BFC --> DB
```

## 3. Function contract table

Disposition key: **Reuse** unchanged · **Wrap** (call as-is behind a new interface) · **Adapt** (targeted change in place) · **Extract** (move logic into a reusable module, keep caller) · **Separate** (keep in its own app/store) · **New** · **Defer**.

| # | Symbol (path:line) | Callers | Calls / side effects | Input → output, IDs, units | Missing / malformed input | Tables & txn; retry | Callers that must keep working; tests | Disposition & reason |
|---|---|---|---|---|---|---|---|---|
| F1 | `CorpusManager.search_bills` (`corpus_manager.py:1376`) | All Bills `:1998`, `find_topic_matches :1812`, Civic Tags page `:2200`, `get_tracked_bills_df :380`, dashboard | SQLite reads only (`instr`/`casefold` on title, description, subjects; `json_each` for id lists) | Kwargs filters → `DataFrame` in legacy CSV column names; `bill_id` is LegiScan int; dates are source strings (`status_date` text) | Non-integer bill ids dropped by `_canonical_bill_ids :313`; unknown jurisdiction labels passed through as codes | Read-only, thread connection; no retry | All bill views; `test_audit_regressions` (corpus scope, topic evidence parity), `test_legiscan_quota.test_keyword_scan_reuses_matching_corpus_revision` | **Wrap.** Zero API calls (verified by source). Use as the state/federal reader for the register projection; do not add municipal rows to `bills`. |
| F2 | `CorpusManager.get_bill_versions` / `get_bill_text` (`:1961`, `:1988-2073`) | `_show_bill_text_modal :493`, `render_amendment_comparison :541` | **May call LegiScan** (`getBill`, `getBillText`) when the 3-hour in-memory version list or `bill_texts` cache misses; writes `bill_texts` | bill_id, doc_id ints → dict | Bill not in corpus ⇒ FK error after 2 requests (AUD-0003, reproduced by auditor) | Commits inline | Bill text modal; `test_version_lookup_reuses_metadata_until_corpus_changes` | **Keep out of register reads.** Add a cache-only reader (`allow_network=False`) for shared dashboard paths. |
| F3 | `CorpusManager.refresh_session` (`:934-1076`) | `run_refresh_job :71` | 1 `getMasterListRaw` + N `getBill` + roll-call fetches; one writer transaction at end (`:1051-1072`); overwrites bill rows in place | session_id, jurisdiction → stats dict | Upstream failure increments `errors`; `last_masterlist` only set when no errors | Separate writer connection; a write-time failure discards paid requests (AUD-0018) | Scheduled refresh, UI sync; `test_selected_jurisdictions_import_once…`, `test_unseen_vote_retry…`, `test_legacy_upgrade_keeps_bill_votes…` | **Reuse unchanged.** Legislative refresh stays the only LegiScan consumer. Register projection runs after it, reading the cache. |
| F4 | `_flatten_bill_to_row` (`:98-160`) | bootstrap, refresh, masterlist fallback | Pure | Raw LegiScan bill → flat row. **History is flattened to a `"; "` string**; only latest text id kept; raw JSON discarded | Missing keys default to "" | — | — | **Reuse; note loss.** Structured history and full text list are not in the cache. Bill-history events in the register can only be parsed from the string (lossy) until raw JSON retention is added (deferred, needs quota-free re-fetch decision). |
| F5 | `_upsert_rollcall` / `_upsert_person` (`:685-733`, `:668-683`) | bootstrap, refresh | Upserts `roll_calls`, `legislator_votes`, `people`; inserts placeholder name `Unknown Profile (ID n)` | LegiScan roll_call_id, people_id ints; `vote_text` as published | Missing `people_id` skipped | Inside caller's txn; idempotent upsert | Roll-call panels, profiles; vote identity tests | **Reuse unchanged.** Absent `legislator_votes` row ≠ No vote (`docs/DATA_DICTIONARY.md:12`). People rows hold latest party/district only. |
| F6 | `sync_people_mapping` (`:1812-1873`) | Legislator Directory admin `:1315,1412,1505` | Writes `people_mapping`; keeps `Manual verified/excluded` | staff roster DataFrame → counts | Ambiguous ⇒ `Ambiguous` | One txn | `test_manually_reviewed_identity_survives_automatic_remapping` | **Wrap as candidate source.** Import `Verified Name and Jurisdiction` as `identity_link.state='candidate'` (owner rule). |
| F7 | `get_votes_for_legislator_by_name` (`:1749-1776`) | Legislator profiles | Read | first/last name → votes when exactly one name match | 0 or >1 ⇒ `[]` | Read | Profiles; `test_federal_profile_queries_do_not_mix_in_state_votes` | **Do not reuse** for the roster backbone (name-only identity). |
| F8 | `bill_research.topic_match_reason` (`bill_research.py:192-211`) | `find_topic_matches :1821,1831`, `personal_topic_tags :218` | Pure. Reads **only** `title`, `description`, `subjects` via `TOPIC_SEARCH_FIELDS :173` | dict + topic rules → `"phrase (Field) \| …"` or `""` | Non-string fields treated as "" | — | Topic Inbox, Daily Review, My tags column; `test_civic_tags.test_private_rules_tag_old_bill…` | **Reuse unchanged** (probe: works on a municipal dict with no `bill_id`). Feed it an adapter dict; field labels say "Summary/Subjects", so the adapter must map staff-report excerpt → `description`. |
| F9 | `bill_research.personal_topic_tags` (`:214-219`) | `render_bill_page :1766`, `_render_bill_card :623` | Pure | dict + topics → list of names | — | — | Same | **Reuse unchanged.** |
| F10 | `bill_research.build_review_queue` (`:120-171`) | Daily Review `:2127` | Pure; identity = sha256(kind, `bill["bill_id"]`, topic, version) `:125`; tracked/notes keyed by `str(bill_id)` | rows → items | **Raises `KeyError 'bill_id'` for a municipal item** (probe) | — | Daily Review; `test_review_detects_real_changes…` | **Adapt.** Accept a typed `target_key` (e.g. `legiscan:bill:123`, `muni:action:…`) and default to `bill_id` for legacy rows so existing review-state hashes stay stable. |
| F11 | `find_topic_matches` (`legiscan_git_sync_update_8_7.py:1811-1831`) | Topic Inbox `:2262`, Daily Review `:2121` | `search_bills` (limit 500) + keyword CSV snapshot | topic → DataFrame with `topic_match_reason`; casts `bill_id` to str | — | Read | Topic Inbox | **Wrap.** Add a sibling `find_register_matches` for non-bill actions; union in the issue view. Do not alter the 500-row bill path. |
| F12 | `civic_tags.suggest_civic_topics` (`civic_tags.py:73-92`) | `render_bill_page :1763`, `rebuild_civic_index :69` | Pure; weights title 3, subjects 3, description 1 | dict → `[{"topic","evidence":[{"phrase","field"}]}]` | Non-strings skipped; text truncated at 16,000 chars | — | `test_civic_tags` (6 tests) | **Reuse unchanged** for local items (probe: CEQA text → "Environment and public lands"). Labels are display strings, not durable IDs; 16 coarse labels, no "CEQA" label. |
| F13 | `civic_index.rebuild_civic_index` (`civic_index.py:19-78`) | `_refresh_civic_tags :24`, `cli.py --task civic-tags :49` | Reads `bills WHERE jurisdiction IN ('CA','US')` read-only; **`DELETE FROM assignments` then reinserts** (`:61-71`); learned phrases capped at 32 | corpus path → counts | Missing corpus ⇒ FileNotFoundError | One `BEGIN IMMEDIATE` txn in `civic_tags.db`; idempotent full rebuild | Civic Tags page, learned phrases | **Keep separate; do not write local actions into it.** Probe: a non-bill row is erased on the next rebuild. PK `(tag, bill_id INTEGER)`. Build a parallel register classification store instead. |
| F14 | `bill_workspace.update_workspace` / `update_bill_note` (`bill_workspace.py:55-67`, `:108-141`) | All note, tracking, topic, review writes | Per-user `.bill-workspace.sqlite3` row keyed by JSON filename; JSON mirror for Git backup | path, default, mutator → value | Conflict ⇒ `NoteConflict` (optimistic) | `BEGIN IMMEDIATE`; append-only `decision_history` | Tracking, notes; workspace tests | **Reuse** for private watches/notes on new target keys; keys are strings, so `muni:action:…` fits without schema change. Shared classifications must **not** live here (private per user). |
| F15 | `JobManager.enqueue_job` (`job_manager.py:136-150`) | `:1521`, `tracker_dashboard.py:100`, `tracker_pages.py:278`, `retry_queued_job :193` | Insert into `system_jobs` | type, jurisdiction, scope, payload → job_id | **Rejects any type not in `CORPUS_JOB_TYPES` (`:137-138`)** (probe). Dedupe drops differently-owned requests (AUD-0015) | `BEGIN IMMEDIATE` | Queue tests `:460-564`, `:946` | **Adapt.** Add a `lane` concept (`corpus` / `municipal`) and municipal job types; dedupe key must include target+version+config, and record additional requesters. |
| F16 | `JobManager.claim_next_job` (`:152-172`) | `_execute_claimed_job :222` | Recovers expired leases; **returns None if any corpus job RUNNING** (`:158-159`); priority = core refresh first | — → job dict | — | `BEGIN IMMEDIATE` | `test_worker_claims_core_refresh_before_queued_optional_work` | **Adapt.** Claim filtered by lane; corpus lane semantics unchanged. Probe confirms a municipal job enqueued behind a running refresh would wait. |
| F17 | `JobManager.worker_ownership` (`:62-75`) | `execute_next_job :215`, `start_job :84` | Exclusive lock file `jobs.db.worker-lock` | — | Busy ⇒ yields False | Process-scoped | `test_two_workers_cannot_claim_shared_sync_at_once`, `test_running_worker_owns_expired_job…` | **Adapt.** Lock file per lane (`jobs.db.municipal-lock`) so a municipal worker can run beside the legislative worker. |
| F18 | `JobManager.heartbeat` / `finish_job` / `_recover_interrupted` (`:174-182`, `:208-229`, `:104-122`) | runner | Lease 5 min, heartbeat 20 s, max 2 attempts | — | Lost claim ⇒ JobConflict | Fenced by `status='RUNNING'` | `test_expired_worker_claim_recovers_once…`, `test_queue_failure_preserves_checkpoint…` | **Reuse pattern.** Municipal stages need per-unit checkpoints (meeting, document), not one job outcome; add `job_units` (new). |
| F19 | `job_runner._execute_claimed_job` (`job_runner.py:221-277`) | `execute_next_job` | Dispatch by type; keyword rescan then **pushes to GitHub** (`:264-267`) | — | Unsupported type ⇒ FAILED | — | Worker tests | **Adapt** via a dispatch table; municipal handlers in a new module. |
| F20 | `scheduled_current_refresh` (`:168-190`) | `cli.py --task scheduled-refresh` | Inline `start_job` (holds corpus lock) | — | Weekend/paused skips | — | `test_weekday_schedule_honors_pause…` | **Reuse unchanged.** The municipal cron is a separate CLI task (new) that only enqueues. |
| F21 | `hearing_calendar.export_calendar` / `normalize_calendar` (`hearing_calendar.py:102-122`, `:42-66`) | Hearing Calendar page | Pure | LegiScan calendar entries → events with sha256 id; "None = unavailable, [] = authoritative empty" | Malformed ⇒ None | — | `test_calendar_export_uses_date_markers…` | **Extract.** The unknown-vs-empty convention and ICS folding are reusable for municipal meetings; field names are bill-specific. |
| F22 | `notifications.capture_status_changes` (`notifications.py:320`) | `Notifications.process` | PostgreSQL `notification_bill_status (owner, bill_id)` | — | One bad workspace stops all (AUD-0016) | — | `test_notifications` | **Defer.** Bill-keyed; register watches need a new change-record table. Notifications are disabled in production per `CURRENT_STATUS.md`. |
| F23 | Saved views (`:1077-1148`, `load_saved_views :184`) | Sidebar | Writes `st.session_state[k]` for widget keys after widgets exist | — | **Crashes on load (AUD-0001)** | JSON file | No test | **Adapt (repair first).** Fix per audit RT before extending saved views to register filters. |
| F24 | `request_budget.admit_legiscan_request` (`request_budget.py:77`) | All LegiScan calls | Reserves quota in `LegiScanQuota` store | data_dir, key, op → denial string or None | Missing key ⇒ denial | Cross-process SQLite | `test_legiscan_quota` (8 tests) | **Wrap for tests.** Patch to raise in register/municipal tests to prove zero calls; compare `LegiScanQuota.summary()["sent"]` before/after in operational checks. |
| F25 | `StaffManager` `member_service_terms` (`staff_manager.py:90-102`), `save_exact_service_term :388`, `fetch_congress_member_terms` (`service_terms.py:46`) | Legislator profile `render_service_terms :1890` | `staff.db`; Congress.gov HTTP | profile_key → dated terms with `precision`, `source_url` | Validated official source host (`service_terms.is_official_term_source :23`) | One txn | `test_session_scope_and_vote_identity`, staff tests | **Extract pattern.** Closest existing "dated term with source and precision", but only CA/US chambers keyed to staff profiles. Local offices need a new `officeholder_terms`. |
| F26 | `staff_manager.resolve_legislator` (`:162-189`) | Workbook ingest | Tiered matching including **unique last name** | — | Ambiguous ⇒ None | — | Staff tests | **Do not reuse** for official identity (name-only tiers). |
| S1 | Sonoma `digital_filings.import_digital` (`digital_filings.py:51-111`) | Package rebuild | Inserts `digital_*`; **drops columns containing Adr/Zip/Phone/ChkNo** (`:67`); idempotent by archive hash (`:53-57`) | workbook rows → observation_id `DIGITAL:<sha24>:<sha10>` | Archive hash mismatch ⇒ ValueError | `BEGIN` via executescript | `verify_digital_filings.py` | **Reuse semantics, not code path.** Stable content-addressed observation IDs and locator retention are the model for finance imports. |
| S2 | Sonoma `add_records.append` (`add_records.py:5-27`) | Manual JSONL updates | `BEGIN IMMEDIATE`; identical replay skipped; requires citations on relationships | — | Unknown field / missing id ⇒ rollback | Atomic | — | **Reuse pattern** for cited manual entry (replay-safe, citation-required). |
| S3 | Sonoma SMART views (`race_cycles.sql:52-90`, `targeted_filing_review.sql:7-22`, `digital_filings.sql:154-167`) | `add_digital`, `race_cycles.add_cycle_collections` | Read-only SQL; **hard-coded `fppc_id='1482098'`, `Elect_Date='2026-06-02'`** | → per-period controls in integer cents | — | Views installed by `build_reader` (writes schema) | `verify_digital_filings.py:24-25`, `verify_race_cycles.py:30-34` | **Extract rules into a generic reconciliation spec** (period control = itemized + unitemized vs summary line, plus cumulative check). Keep views as the regression oracle. |
| V1 | CivicData `Importer.import_file` (`core/importer.py:22-163`) | `AppAPI.start_import :38` | One transaction, 10k batches; keeps full `raw_data` JSON | CSV path, mapping → `{status, file_id}` | Exceptions roll back and print traceback | Single txn; **re-import duplicates rows** (probe) | Desktop import | **Adapt if retained** (add source voter ID column + uniqueness, file hash, redacted logging). |
| V2 | CivicData `AppAPI._build_filter_conditions` (`core/api.py:45-107`) | search, count | **Interpolates `district_` keys and election names into SQL JSON paths** (`:74-77`, `:85-87`); `bulk_update_custom_data` interpolates `key` (`:274`) | filters dict → SQL | Unvalidated keys | — | — | **Adapt before any network exposure.** Safe only because the desktop bridge has a single trusted page. |
| V3 | CivicData `get_voter_detail` (`:140-157`) | Record modal | Returns `raw_data` including unmapped columns | id → full record | Missing ⇒ None | Read | — | **Adapt.** Field allowlist per role in any authenticated version. |

## 4. Probe results

From [probes/probe_policy_trackr.py](probes/probe_policy_trackr.py) (temp dirs, no network):

| # | Check | Result | Meaning |
|---|---|---|---|
| 1 | `topic_match_reason(municipal_item, CEQA rule)` | `'ceqa (Title) \| environmental quality act (Summary)'` | Matcher is target-agnostic. |
| 2 | `personal_topic_tags(municipal_item, …)` | `['CEQA']` | Private auto-tags work on local items. |
| 3 | `suggest_civic_topics(municipal_item)` | `['Environment and public lands']` | Shared tags work; coarse label. |
| 4 | `build_review_queue(..., [municipal_item])` | `KeyError 'bill_id'` | Review queue assumes LegiScan identity. |
| 5 | `enqueue_job('municipal_discovery', …)` | `ValueError: Unsupported sync job type.` | Queue is corpus-only. |
| 6 | `claim_next_job()` while an inline `incremental_refresh` is RUNNING | `None` | Single lane: municipal work would wait behind legislative refresh and vice versa. |
| 7 | after the refresh finishes | claims the queued job | Lane resumes. |
| 8 | Insert a non-bill row into `civic_tags.db.assignments`, rebuild | before 1, after 0 | Derived index is wiped and rebuilt; unsafe for local classifications. |

## 5. Can a municipal item reuse the matcher? Can municipal jobs use the worker?

**Matcher: yes, with a typed adapter.** `topic_match_reason`, `personal_topic_tags` and `suggest_civic_topics` read only `title`, `description`, `subjects`. They work on a municipal dict now. What assumes a LegiScan bill ID is everything *around* them:

| Assumption | Where | Needed for local items |
|---|---|---|
| Search source is `bills` | `find_topic_matches :1812` → `search_bills` | Register search over `public_actions` + FTS (new) |
| Review identity uses `bill["bill_id"]` | `build_review_queue :125,136,155,164` | `target_key` with legacy default |
| "Seen" list stores bill ID strings | `saved_topics.json` `seen`, `update_review_item :1862`, `:2278` | Store prefixed target keys; legacy bare digits stay bills |
| Shared tag storage is `(tag, bill_id INTEGER)` and rebuilt from bills | `civic_index.py:30-33,61-71` | New `classifications` keyed by `target_type`, `target_id`, `target_version` |
| UI row rendering expects bill columns | `render_bill_page :1756-1777` (`bill_number`, `session`, `status_stage`) | Separate register table renderer; reuse column config |
| Tracking/notes keys are `str(bill_id)` | `get_tracked_bills_df :393` keeps only decimal IDs | Prefixed keys are ignored by bill views today (good: no breakage), need their own loader |

**Worker: yes, as a second lane, without changing legislative behavior.** Required changes are bounded to `job_manager.py` and `job_runner.py`:

1. `system_jobs` gains `lane TEXT NOT NULL DEFAULT 'corpus'`, `priority`, `dedupe_key`, `not_before` (new migration v2; existing rows default to corpus).
2. `enqueue_job` validates type against a per-lane registry; corpus types keep today's dedupe.
3. `claim_next_job(lane='corpus')` keeps the exact current SQL for the corpus lane; the `_active_corpus_job` block applies only to that lane.
4. A municipal worker process (`cli.py --task municipal-worker`) uses its own lock file and never constructs a `CorpusManager` with an API key (pass `api_key=""` so `_api_get` would be denied by `MISSING_KEY`), which makes "zero LegiScan calls" structural as well as tested.
5. SQLite contention: the municipal lane writes `register.db` and evidence files, not `bills.db`. It touches `jobs.db` only for short claim/heartbeat transactions, as today.
