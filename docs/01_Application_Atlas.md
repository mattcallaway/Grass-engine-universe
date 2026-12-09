# Existing applications and technical atlas

Revision inspection used the default branch of each repository and the supplied Sonoma files. The LegiScan and CivicData archive comments match their Git heads. The TSV indexes alongside this document give exact file paths and Python symbol locations.

| Project | Inspected revision | Source and docs |
|---|---|---|
| Umbrella | Empty main | [GitHub](https://github.com/mattcallaway/Grass-engine-universe) |
| Policy Trackr | 831743061df2dbaeb87af2ff42d82c8c93635fee, Apr 4 2026 | [Source](https://github.com/mattcallaway/legiscan_private/tree/831743061df2dbaeb87af2ff42d82c8c93635fee) |
| CivicData | 14ff094422b1a00132b0368a12b1fb4c2f076389, Jul 16 2026 | [Source](https://github.com/mattcallaway/local_voter_file_app/tree/14ff094422b1a00132b0368a12b1fb4c2f076389) |
| Priority Precinct Generator | 61dafdfdc5ddbee521800d6f869abb9f0511dabf, Jul 16 2026 | [Source](https://github.com/mattcallaway/priority_precinct_generator_beta/tree/61dafdfdc5ddbee521800d6f869abb9f0511dabf) |
| Sonoma Political Reader | Supplied standalone v5 and Sebastopol ZIP | See [snapshot analysis](02_Sonoma_Reader.md) and [source checksums](input_sha256.txt) |

## Policy Trackr

**Normal path.** `legiscan_git_sync_update_8_7.py` is the README launch target and contains the Streamlit workspace and admin views. `legiscan_comprehensive_tracker.py` is a separate legacy API-to-file script. `cli.py` defines maintenance commands, with `job_runner.py` wrapping bootstrap, refresh and rescan. `corpus_manager.py` handles cached sessions, bootstrapping, refresh and queries. `legiscanner.py` runs keyword-driven API searches and data flattening with local file outputs. `staff_manager.py` and `staff_sources.json` are separate staff intelligence input and mapping surfaces. Sync and deployment helper scripts include historical versions. Their presence verifies available source, while live deployment and scheduled usage remain unverified.

**Storage and dependencies.** Corpus tables include `sessions`, `bills`, `bill_texts`, `keyword_matches`, `roll_calls`, `legislator_votes`, `people`, `people_mapping` and `sync_meta`. `job_manager.py` records run status and counters in SQLite `system_jobs`. `auth.py` uses a JSON user store, bcrypt and Streamlit session state. The source includes user workspaces and key settings. Runtime dependencies listed include Streamlit, pandas, requests, bcrypt, openpyxl and python-dateutil. No tracked CI configuration or test directory was found at the inspected head. The listed production URL is owner-supplied and live behavior was not verified. The CLI imports `_CorpusManager` and `_CORPUS_AVAILABLE` from `corpus_manager.py`, which defines neither name at this revision. The Streamlit entry point instead imports `CorpusManager` under its own alias. The attempted CLI smoke check stopped at a missing requests dependency in this environment. Resolve the import mismatch and run a clean CLI smoke test before depending on the headless entry point.

**Reuse.** Use owner-approved public fields from a corpus export or a read-only snapshot connector. Preserve upstream bill, document, person, roll-call and session IDs. Make provider timestamps and refresh status visible. Keep user notes, settings, account files and credentials outside this feed. Existing job telemetry can inform a common job history. A durable queue still needs leases, deduplication and recoverable checkpoints. Verify separately how the deployed app is launched, which revision is running, what API plan and data rights apply, and whether unattended refresh is already scheduled.

## CivicData

**Normal path.** `main.py` creates a desktop window through pywebview. `web/app.js` invokes `core/api.py` through the JavaScript bridge. These methods are local application calls. `Importer.get_columns` reads UTF-8 with BOM support, and `import_file` uses a mapped CSV, transaction and batched inserts. It keeps the raw row. The schema stores mapped identity and address data, districts, precinct, phones, history and lists.

**Storage and workflow.** SQLite uses WAL, indexes on key filters, and an FTS5 external-content table with update triggers. The bridge implements search, counts, record detail, imports, file deletion and list operations. The database comment describes tags as no longer exposed, while JavaScript still contains tag bridge calls. Inspect rendered markup and test the tag UI before relying on the comments or call sites. The [bridge index](civicdata_bridge.tsv) records the calls. Desktop packaging is described in the README. The tracked launch scripts and OS-specific pywebview dependency are evidence of intended deployment. A synthetic CSV smoke check verified mapped import, raw-row retention and SQLite FTS prefix matching. Desktop startup, scale and export behavior need runtime verification. The HTML loads a remote Google Fonts stylesheet, so fully offline UI operation deserves an explicit check. The database retains restricted input including unmapped columns. Platform integration should begin with public files flowing down to the desktop.

## Priority Precinct Generator

**Normal path.** `app.py` is the Streamlit front end. `main.py` coordinates the scoring pipeline. `file_manager.py` manages inputs, while `contest_manager.py` inspects file formats, normalizes headers, reconciles precincts, retains classification configuration and drives calculations. `contest_signal_model.py` holds additional contest modeling. `geo_processor.py` handles district and city overlays and area calculations. Current district assignment uses an in-polygon representative point and intersection in EPSG:3857, while area metrics use EPSG:5070. A single representative point cannot estimate split area shares. `core_diagnostics.py` writes diagnostic outputs. The tracked generators, tests and fixtures provide a starting point for verification.

**Reuse.** Evaluate the file inspection and SOV normalization routines with public election fixtures. Extract spatial overlay and district assignment as independent utilities only after testing them against split precincts, identifier changes and boundary vintages. The README describes a voter-file-first workflow, fallback to a scale proxy when spatial density is unavailable, and production contest enrichment checks. Distinguish documented tests from tests executed in this review. Fixtures, audit maps, drift reports, repair notes and theory are in the upstream inventory. Keep voter-dependent rankings out of the first shared release.

## Configuration and boundaries

| Area | Where to inspect | Review concern |
|---|---|---|
| Legislative settings | `config.py`, `config.json`, auth settings, CLI | Record field names and precedence. Manage live secrets in hosting. |
| CivicData local storage | `main.py`, `core/database.py`, launch scripts | Check OS data path and local backup policy before broader rollout. |
| Precinct inputs | `file_manager.py`, `contest_manager.py`, tracked docs | Separate fixtures, production inputs, derived outputs and authority dates. |
| Sonoma rebuild | `START_HERE.md`, `build_reader.py`, phase importers and manifests | Restore the original workbook editions and source packets before an end-to-end rebuild from raw records. |
| Existing meeting importer | Prior project context describes WordPress RSS/ICS, `wp_external_events` and calendar shortcodes | Source code was not supplied. Request the Code Snippets export before evaluating reuse of parser logic. |

No tracked standalone LICENSE file was found in the three app checkouts. Review downstream distribution permissions and third-party data terms before publication. The supplied Sonoma artifact is inventoried as an independently versioned project.
