# 01 — Revision and source inventory

Discovery date: 2026-12-09 (Pacific). Every checkout was read-only. Local clones are in `GrassRootsEngine/_discovery/` (not a Git repository). No push to the application repos, no deployment, migration or production data change. All three GitHub repos are public (checked via the GitHub API); a history scan found no committed secrets or data files apart from an empty `voter_data.db` on a CivicData branch.

## 1. What was inspected

| Source | Branch / artifact | Revision or hash | Inspected | Confidence |
|---|---|---|---|---|
| Grass Engine Universe (plans) | `main` | `e9b3ce0` (2026-12-09 02:05), rechecked at `3d9d4ab` (02:52), which adds `AGENTS.md`, `docs/CODE_INTELLIGENCE_STANDING_ORDER.md`, the indexed wishlist (GE-001…GE-042) and the wishlist implementation roadmap | Root README, ROADMAP, `docs/roadmaps/README.md`, all six linked roadmap/design docs, `docs/01`–`08`, and the TSV indexes (`source_inventory`, `python_index`, `sonoma_sqlite_atlas`, `sonoma_reader_collections`, `civicdata_bridge`, `input_sha256`) | High (current plan of record) |
| Policy Trackr / LegiScan | `main` | `fcd557a` (2026-12-09 01:30) | Full source of every active module, tests, CI workflow, deploy script, README, `docs/*`, `docs/techmap/CURRENT_STATUS.md`, audit `2026-12-09-0102-main` (findings.json, agent handoff) | High for source; see deployment row |
| Policy Trackr code baseline | `improved-exp` | `95d5f75` (2026-11-23) | `git diff 95d5f75 fcd557a` = 19 docs files only. **Code at `main` is identical to `improved-exp`** and to the audited revision. | High |
| Policy Trackr other branches | `improved` `86b33a0`; `restore-point-main` `8317430` (2026-04-04) | Heads only | `8317430` is the revision the older Universe atlas inspected (see contradictions) | High |
| Policy Trackr active deployment | VPS | **Owner-reported (2026-12-09): `improved-exp` (`95d5f75`), workers live.** The visible API Quota tab exists only from `95d5f75`, so the deployed web code matches the analyzed code. See [07 D7](07_Owner_Decisions_and_Design_Updates.md#d7--production-is-improved-exp-95d5f75). Earlier note: `tools/deploy_tracker_vps.sh:62` installs only commits on `improved-exp` into `/srv/policy-trackr-improved-exp-<sha>`; `docs/OPERATIONS_RUNBOOK.md:18` records an earlier healthy VPS checkout at `221f279` (2026-11-23, an ancestor of `95d5f75`) | Not reachable from here | Low |
| Sonoma Political Reader | `Downloads/Sonoma_Political_Database_Sebastopol.zip` (198,009,689 bytes, 2026-12-09 00:25) | SHA-256 `ad68b839…de7ca9` — **matches** `Grass-engine-universe/docs/input_sha256.txt` | Extracted everything except `sources/` (666 archived source members left in the ZIP) to `_discovery/sonoma_sebastopol_ro/`. Inspected `sonoma.sqlite` read-only (URI `mode=ro`), all `*.sql`, `build_reader.py`, `add_records.py`, `digital_filings.py`, `race_cycles.sql`, `targeted_filing_review.sql`, verify scripts and release notes | High |
| Sonoma SQLite snapshot | inside the ZIP | `sonoma.sqlite` 64,163,840 bytes, SHA-256 `0b18d2a4…57b570`; `PRAGMA user_version` = 0 (unversioned); `quick_check` ok; 0 FK violations; 79 tables, 71 views, 98 indexes (10 explicitly named) | Read-only queries only | High |
| Sonoma Reader HTML | `Downloads/Sonoma_Reader_v5.html` | 30,360,088 bytes, SHA-256 `737f61c9…84d8b` — matches the plan's byte-for-byte rebuild claim | Hash only (not re-rendered) | High |
| Other Sonoma editions present | `Sonoma_Political_Database{,(1)}.zip`, `_Blank_Contest_Recovery`, `_Drive_Filing_Recovery`, `_Multicycle_Audit`; six older `Sonoma_Reader*.html` | Hashes recorded in [§5](#5-artifact-hashes) | Not opened. They predate the Sebastopol package. | — |
| CivicData / Local Voter File App | `main` | `14ff094` (2026-07-16) | Full source: `main.py`, `core/api.py`, `core/database.py`, `core/importer.py`, `web/app.js` bridge calls, `web/index.html` | High |
| CivicData branches | `feature/canvass-map` `e758a5e` (2026-04-17); `integration/ciab-adapter-source` `4d9cdc0` (2026-04-11) | Diff stats; the committed `voter_data.db` on the integration branch was opened read-only for **row counts only** (0 voters, 0 files, 4 seed tags) | Medium |
| Municipal calendar sources | Universe specs only | — | No live fetch performed (plan states local CLI got HTTP 403 on both Legistar calendars). Browser observations in the spec are treated as source observations. | Medium (not VPS-verified) |
| Legacy calendar importer (WordPress RSS/ICS, `wp_external_events`) | — | **Not found.** Searched Downloads, Documents, Desktop, OneDrive, scratch dirs. The `wpms-*.code-snippets.json` files in Downloads are a booking/practitioner system, unrelated. | — | Gap |
| Staged codebase integration plan | — | **Not supplied / not found** in the Universe repo or local folders | — | Gap |

## 2. Tests executed (isolated fixtures)

| Test | Environment | Result |
|---|---|---|
| Policy Trackr `python -m unittest discover -s tests` | Fresh venv `_discovery/.venv-lp` from hash-locked `requirements.lock` (`pip check` clean); `DATA_DIR` = new temp dir; `API_KEY` empty; `LEGISCAN_BACKGROUND_JOBS=0` | **78 run, OK, 1 skipped** (PostgreSQL notification integration needs `TEST_NOTIFICATION_DATABASE_URL`). Matches `CURRENT_STATUS.md`. |
| Seam probe ([probes/probe_policy_trackr.py](probes/probe_policy_trackr.py)) | Same venv, temp dirs, no network | See [02 §4](02_Caller_Callee_Map_and_Contracts.md#4-probe-results). Topic matcher accepts a municipal dict; review queue raises `KeyError 'bill_id'`; queue rejects a municipal job type; claims block while a legislative job runs; civic index rebuild deletes foreign rows. |
| Sonoma control checks ([probes/smart_trace.py](probes/smart_trace.py), [probes/smart_trace2.py](probes/smart_trace2.py), [probes/smart_notices.py](probes/smart_notices.py)) | Read-only URI against the extracted snapshot | All seven `verify_digital_filings.py` SQL assertions re-run read-only: **PASS** (including SMART `(3, 45, 22197500, 112500, 22310000, 0)`). |
| CivicData synthetic import ([probes/probe_civicdata.py](probes/probe_civicdata.py)) | Temp DB, two synthetic rows, `core.database` + `core.importer` only (no pywebview) | Import works; **re-importing the same file doubles the rows (2 → 4)**; source voter ID survives only inside `raw_data`; FTS prefix search works. |
| Not run | — | Playwright smoke (`tools/smoke_browser.py`), Sonoma `verify_release.py` browser path, CivicData desktop window, any live LegiScan / Legistar / NetFile request. |

## 3. Current source vs deployment vs legacy

| Item | Status |
|---|---|
| Policy Trackr entry point | `legiscan_git_sync_update_8_7.py` (2,971 lines), Streamlit. Live drop-in runs it with `--server.address=0.0.0.0 --server.port=8501` (`deploy_tracker_vps.sh:154`). |
| Policy Trackr worker | `python cli.py --task worker` (`cli.py:90-98`), separate systemd unit per README; **deploy script restarts only `streamlit.service`** (AUD-0026), so worker/timer may run older code. |
| Policy Trackr schedule | README `policy-trackr-bills.timer` → `cli.py --task scheduled-refresh --states CA,US`, Mon–Fri 07:00 Pacific (`README.md:263-288`). Runs **inline** through `JobManager.start_job` (not the queue). Whether installed on the VPS: unverified. |
| Policy Trackr legacy/dead | `legiscan_git_sync_update{,_2,_3}.py`, `legiscan_comprehensive_tracker.py` (calls LegiScan without the quota gate), `install_deps_bat_5.txt`, `sync_staff_directory.py`; `staff_sources.json` unread (AUD-0063/0045/0072). Do not reuse. |
| Sonoma Reader | Offline single-file HTML regenerated by `build_reader.py`; **the build writes views into the SQLite file** (`build_reader.py:18`, `reader_data.install_views`). No server deployment. |
| CivicData | Desktop pywebview app; DB file `voter_data.db` beside the code (`main.py:9`). `webview.start(debug=True)` whenever not frozen (`main.py:32`). No deployment. |
| Municipal | Nothing executable exists. Policy Trackr's `hearing_calendar.py` handles only LegiScan bill calendars. |

## 4. Contradictions and stale claims that still matter

| # | Claim (where) | What the current evidence shows | Resolution used |
|---|---|---|---|
| C1 | "No tracked CI configuration or test directory… CLI imports `_CorpusManager`… which corpus_manager defines neither" (`Grass-engine-universe/docs/01_Application_Atlas.md:8,17`, `08_Research_Log.md:8`) | That atlas inspected `8317430` (April). At `fcd557a`: `tests/` (78 tests) and `.github/workflows/regression.yml` exist; `cli.py:10` imports `CorpusManager` correctly. `_CorpusManager`/`_CORPUS_AVAILABLE` are now only aliases inside the main app (`legiscan_git_sync_update_8_7.py:987-989`). | Current source wins. The Universe atlas and `python_index.tsv`/`source_inventory.tsv` should be regenerated against `fcd557a`. |
| C2 | CI gate | `regression.yml` triggers only on `improved` / `improved-exp`, not `main` (AUD-0027), yet `main` is now canonical. Deploys come from `improved-exp`. | Treat `improved-exp` == `main` today; any implementation branch must keep them aligned or fix the trigger first. |
| C3 | Universe README: "CivicData … Outside the first release"; Expanded plan §5: voter file stays in a **local companion**, nothing syncs back to the VPS | Owner decision in this request: CivicData is for a **private, password-protected app**; compare local store vs authenticated private integration. | Both options are mapped in [03 §6](03_Schema_and_ID_Crosswalk.md#6-civicdata-private-boundary) with authorization points. The local-companion constraint is kept as Option A; Option B requires the owner to revise the Expanded plan. Still a live product decision (Q-C1). |
| C4 | "Topic Inbox and Civic Tags" presented together as the classification engine (Expanded plan, Ingestion design) | They are two unrelated mechanisms: **Topic Inbox** = per-user private literal phrase rules in JSON (`saved_topics.json`), evaluated live; **Civic Tags** = a shared, derived `civic_tags.db` rebuilt wholesale from `bills` with 16 fixed labels. Neither has taxonomy versions, review decisions, locks, or a target type. | Plan for both, but the shared issue register needs a third, new persistence layer (`issue_memberships` + `classifications`). |
| C5 | "Durable worker queue with claims, heartbeats, retry" (Ingestion design §"What the inspected repository gives us") | True for 5 corpus job types only. The queue is single-lane: `claim_next_job` returns nothing while any corpus job is RUNNING (`job_manager.py:158-159`) and `enqueue_job` rejects other types (`:137-138`). No priority, cancel, backoff or per-stage checkpoint. | Reuse the table and lease pattern; add a separate municipal lane (see 02, 06). |
| C6 | People mapping labelled "Verified Name and Jurisdiction" | `sync_people_mapping` (`corpus_manager.py:1812-1873`) assigns it from a **normalized-name + jurisdiction (+chamber) unique match**. `get_votes_for_legislator` accepts it as verified (`:1745`). | Conflicts with the owner rule "a name match alone cannot establish identity". Import these as `candidate` identity links, not `reviewed`. Only `Manual verified` maps to reviewed. |
| C7 | Sonoma "72 collections"; HTML vs SQLite counts | Confirmed: 2,426 entities / 596 filings / 2,584 relationships / 5,431 money records in SQLite; HTML collection counts have different grains. | No conflict; keep grains separate in any import manifest. |
| C8 | Ingestion design §4 says to "reuse existing `people_mapping`" as legacy input | `people` and `people_mapping` are overwritten in place on every import (`_upsert_person` `:668-683`); party/district/role history is not kept. | Reuse as an input only; dated terms must come from a new `officeholder_terms` table. |
| C9 | ROADMAP 4a "Reproduce SMART Measure B to the cent" | Reproduced from the snapshot, but the control's own `verification` column says **"Original Schedule A not verified; public search and export checked"** — it is export-to-export, not PDF-to-export. 14 Form 497 notices for the same committee in the same window are unlinked. | Treat the control as "export-reconciled, originals pending" in Explain This Total (see 03 §5). |

## 5. Artifact hashes

| File (Downloads) | SHA-256 |
|---|---|
| `Sonoma_Political_Database_Sebastopol.zip` | `AD68B839E69DCE2CCFA728DB8188DF0E23F6DEF182DB96F342342EE564DE7CA9` (pinned edition) |
| `Sonoma_Reader_v5.html` | `737F61C9A76113518296860306EE942D0A90C88D09D021C55DBAE15F77E84D8B` |
| `Sonoma_Political_Database_Blank_Contest_Recovery.zip` | `B6110E527AFD3824BC262F8238F062D15AB0A5FB2F4A886CFCACA66211D8AFE4` |
| `Sonoma_Political_Database_Drive_Filing_Recovery.zip` | `B9AF404CA598082D47CF114F33E7181C0DAE106FD77BB253F2DFE258D262C07C` |
| `Sonoma_Political_Database_Multicycle_Audit.zip` | `83E93EC84B02AAAAD0F822508290CB42DD4149D32FDA56A40293D8654D555B3D` |
| `Sonoma_Political_Database (1).zip` | `36B0C2A61B5A0516928F9DA6CCBBBF62E9F55C9420FB875C8228A888F6219C29` |
| `Sonoma_Political_Database.zip` | `A6F33A08D00EB7A84BC0F72136A3E0E16F2C7CB18CBE15AA24AB8D0BA288DC0C` |
| `sonoma.sqlite` (inside pinned ZIP) | `0B18D2A4D5471C75613A35EB500B8F612950089B9C25B3A15809EE714357B570` |

## 6. Access gaps (non-blocking unless noted)

| Gap | Blocks | Ask |
|---|---|---|
| Deployed VPS revision, unit files, `DATA_DIR` contents, whether the worker and timer are enabled | Exact compatibility test for stage 0; zero-call baseline | `git -C <WorkingDirectory> rev-parse HEAD`, `systemctl cat streamlit.service <worker> policy-trackr-bills.timer`, `ls -la $DATA_DIR` (names/sizes only) |
| Size and session coverage of production `bills.db` | Performance budget for register projection | `SELECT jurisdiction, count(*) FROM bills GROUP BY 1`; `SELECT count(*) FROM roll_calls`, `legislator_votes` |
| VPS outbound access to Legistar/Granicus | Stage M1 adapter choice | Run the read-only preflight in [05 §7](05_Municipal_Engine_Build_Spec.md#7-vps-preflight-before-enabling-cron) |
| Legacy WordPress calendar importer source | Only reuse of old parser logic (low value) | Code Snippets export, if it still exists |
| CivicData production DB location and size | CivicData option sizing | Path and row count only; no content |
