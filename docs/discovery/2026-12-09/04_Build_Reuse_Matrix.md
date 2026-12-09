# 04 — Build / reuse matrix by feature

Disposition key as in 02. "Tests" = existing tests that must stay green (all in `legiscan_private/tests/` unless noted). Effort is relative (S/M/L).

| Feature | Disposition | Reuse from (code reference) | Change or build | Tests that cover today | New tests needed | Effort |
|---|---|---|---|---|---|---|
| Legislative corpus refresh (state/federal) | **Reuse unchanged** | `CorpusManager.refresh_session` `corpus_manager.py:934`, `bootstrap_session :549`, timer + `scheduled_current_refresh` `job_runner.py:168` | None. Register projection reads after refresh. | `test_selected_jurisdictions_import_once…`, `test_unseen_vote_retry…`, `test_weekday_schedule_honors_pause…`, `test_legacy_upgrade_keeps_bill_votes…` | — | — |
| Cache-only corpus reader for shared views | **Wrap** | `search_bills :1376`, `get_roll_calls_for_bill :1719`, `bill_texts` reads | New `LegislativeCacheReader` that never calls `_api_get`; text/version misses ⇒ coverage gap | `test_search_thread_cannot_observe…` | Zero-call test patching `admit_legiscan_request` to raise; quota `sent` unchanged | S |
| Shared issue register (`public_actions`, `issues`, `issue_memberships`) | **New** | — | `register.db` schema + projector + query service | — | Replay idempotency; level-neutral ordering; standalone local action visible | M |
| State/federal → register projection | **New (thin)** | Reads `bills`, `sessions`, `roll_calls`, `legislator_votes` | One action per (bill, change_hash) current status; one per roll call; skip history parsing in slice | — | Same `change_hash` replay ⇒ no new rows; new hash ⇒ new version, old citation intact | S |
| Topic matcher on local items | **Reuse unchanged** | `topic_match_reason` `bill_research.py:192`, `personal_topic_tags :214`, `suggest_civic_topics` `civic_tags.py:73` | Adapter dict `{title, description, subjects}` from item title, staff-report/motion excerpt, body + item type | `test_civic_tags` (6) | Municipal adapter fixture → expected reasons and evidence fields | S |
| Topic Inbox listing for non-bill targets | **Wrap** | `find_topic_matches :1811` | Sibling `find_register_matches` over register FTS; union in issue view | none for the page | Topic with seen bill IDs keeps legacy behavior | S |
| Daily Review for non-bill targets | **Adapt** | `build_review_queue :120` | `target_key` with legacy `bill_id` default (hashes unchanged for bills) | `test_review_detects_real_changes…` | Municipal item does not raise; legacy queue keys stable | S |
| Shared classification persistence | **New** | Civic dictionary + Topic rules as methods | `classifications`, `taxonomy_versions`, `review_decisions`, locks | — | Classifier outage leaves evidence searchable; retry preserves manual lock | M |
| Civic Tags index | **Keep separate** | `rebuild_civic_index` `civic_index.py:19` | No writes from municipal path (rebuild wipes foreign rows — probe 8) | `test_shared_index_learns_and_retags…` | Guard test: register classifications survive a civic rebuild | — |
| Private notes, tracking, watches on new targets | **Reuse** | `bill_workspace.update_workspace :55`, `update_bill_note :108` | String keys `muni:action:…`; bill views already ignore non-decimal keys (`:393`) | workspace tests | Prefixed key round-trip; Tracked Bills unaffected | S |
| Saved views across data types | **Adapt (repair first)** | Sidebar `:1077-1148` | Fix AUD-0001 (write widget keys via callback), then add register filters | none | AppTest: load preset/custom view | S→M |
| Durable job lanes | **Adapt** | `JobManager` `job_manager.py:22-264`, runner `job_runner.py:213-277`, `cli.py:90` | Migration v2: `lane`, `priority`, `dedupe_key`, `not_before`; lane-filtered claim; per-lane lock; `job_units` checkpoints | `:460`, `:490`, `:512`, `:537`, `:946`, `:1320`, `:1344`, `:1367`; quota `:161` | Municipal claim never blocks corpus claim and vice versa; corpus claim SQL unchanged; restart mid-unit resumes | M |
| Municipal cron trigger | **New** | Pattern from `scheduled_current_refresh` | `cli.py --task municipal-discover` enqueues only; debounced by dedupe key | — | Overlapping cron runs ⇒ one job | S |
| Source registry | **New** | — | `sources` table + admin page | — | — | S |
| Legistar HTML adapter (County, Santa Rosa) | **New** | — (spec: Calendar/Ingestion spec §1–3) | Calendar grid parse, detail page, View.ashx links, LegislationDetail attachments, HistoryDetail votes | — | Frozen-HTML fixtures from spec pilot list | L |
| Granicus RSS discovery | **New** | — | Feed parse → aliases, discovery-only | — | Feed OK + attachment 403 ⇒ intake task | S |
| CivicEngage Agenda Center (Cloverdale, Healdsburg) | **Defer** (after pilots) | — | Document-first adapter | — | — | M |
| Content hashing + document versions | **New** | Pattern: Sonoma content-addressed IDs `digital_filings.py:74-80` | Evidence store + `document_versions` | — | Same URL new bytes ⇒ new version, old kept | S |
| PDF/HTML text extraction | **New** | `bill_research._BillTextParser :32` (HTML visible text) for HTML pages only | PDF text layer, page locators, extractor version | `test_amendment_diff_ignores_markup_and_scripts` (`:225`) | Page locator round-trip | M |
| OCR fallback | **New / Defer** | — | Only when text layer empty; stays `review_pending` | — | Injected ambiguous value stays out of verified views | M |
| Meeting/item/motion/vote normalization | **New** | — | Per 05 spec; consent scope; no inference from mover/attendance | — | Pilot fixtures (County 2026-06-02 item 6; Santa Rosa 2026-10-13 item 13.1) | L |
| Named-vote publication gate per body | **New** | — | Body flag; off until 2b passes | — | Disabled body shows outcome + "votes unavailable" | S |
| Universal intake page (upload, link, paste, cited entry) | **New** | `resolve_attachment` `bill_workspace.py:156` (safe path), Sonoma `add_records` replay rules | Streamlit page, same pipeline as scheduled | — | Upload resolves gap; no-citation entry stays draft | M |
| Coverage queue and visible failures | **New** | Pattern: `normalize_calendar` None-vs-[] `hearing_calendar.py:42-66`; `calendar_refresh_failure_summary :69` | `coverage_records`, record-level badges, retry/upload/enter actions | `test_calendar_failures_reach_the_job_log…` | Failed scan never renders as empty list | M |
| Cross-references (local ⇄ bill) | **New** | `search_bills(query=…)` for candidate lookup within jurisdiction+session | Exact citation parser + reviewed `record_links` | — | Reused bill number across sessions ⇒ candidate, not verified | M |
| Elected roster and dated terms | **Extract + New** | `member_service_terms` `staff_manager.py:90-102`, `service_terms.is_official_term_source :23`, `fetch_congress_member_terms :46` | `office_seats`, `officeholder_terms` for county/city; seed CA/US terms | `test_session_scope_and_vote_identity`, staff tests | Name-only match never creates reviewed link | M |
| Identity links | **New** (input from `people_mapping`) | `review_vote_identity :1901` (admin decision pattern) | `identity_links` with candidate/reviewed/rejected + reversal | `test_manually_reviewed_identity_survives…` | Reversal reindexes affected votes | M |
| Legislator Directory with local roles | **Adapt** (after AUD-0002) | profile pages `:2548` | Add verified local terms and actions | none | — | M |
| Finance import from Sonoma snapshot | **New adapter** (stage 4) | Sonoma rules (03 §5), `add_records` replay pattern | Staging import with snapshot hash; promote reconciled rows | Sonoma `verify_digital_filings.py`, `verify_race_cycles.py` as oracle | SMART three-period control to the cent from imported rows | L |
| Explain This Total | **New** (stage 4e) | SMART control views as oracle | `calculations`, `calculation_rows`, UI drawer | — | Reviewer reproduces 22,310,000¢ with listed rows; notices shown as excluded-pending | M |
| Watches / notifications on register changes | **Defer** | `notifications.py` (bill-keyed, PostgreSQL, disabled in prod) | Change records first; email later | `test_notifications` | — | M |
| Local model enrichment | **Defer** | — | Separate leased job | — | — | — |
| CivicData search/import | **Separate** (Option A) or **Adapt** (Option B) | `core/importer.py`, `core/api.py` search/detail | Source-ID column + uniqueness, file hash, parameterized filters, field allowlist, auth | none in repo | Synthetic duplicates, same-name pairs, authz denial | M (A) / L (B) |
| Precinct scoring | **Out of scope** | — | — | — | — | — |
| Hearing calendar ICS for municipal meetings | **Extract** (optional) | `export_calendar` `hearing_calendar.py:102` | Generalize summary fields | `test_calendar_export_uses_date_markers…` | — | S |
| Deploy/ops prerequisites | **Adapt** | `tools/deploy_tracker_vps.sh`, `tools/rehearse_restore.py` | Backup before migration (AUD-0025), restart worker units too (AUD-0026), bind 127.0.0.1 (AUD-0065) | `test_quiesced_data_backup_restores_independent_instance` | Restore drill includes `register.db` + evidence store | S |

## Genuinely new (no existing code to adapt)

1. Shared issue register schema and query/FTS service.
2. Evidence store (content-addressed), document versions, evidence locators.
3. Municipal source registry, Legistar adapter, Granicus feed adapter, VPS preflight.
4. Meeting/agenda/motion/vote normalization and named-vote gate.
5. Universal intake page and coverage queue with record-level recovery actions.
6. Versioned classification store with review decisions and locks.
7. Typed cross-references with evidence.
8. Office seats, dated officeholder terms for local bodies, reviewed identity links.
9. Finance staging import, transaction matching, calculations and Explain This Total.

## Highest-value reuse

1. Literal topic matcher and civic dictionary (target-agnostic, tested).
2. Queue lease/heartbeat/fencing pattern and migration helper (`sqlite_schema.migrate_schema`).
3. Quota gate as the single "zero LegiScan calls" assertion point.
4. Workspace JSON + optimistic concurrency for private notes on any string key.
5. Sonoma's reviewed counting vocabulary, content-addressed observation IDs and control SQL as regression oracle.
