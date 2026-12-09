# 08 — Pre-upload and pre-installation verification checklist

Use this before any Grass Engine code, database or data set is uploaded to or installed on the private server. It applies to every stage in [06](06_Staged_Plan_First_Slice_and_Questions.md) and to the decisions in [07](07_Owner_Decisions_and_Design_Updates.md). Tick each box and record the evidence (command output, hash, screenshot or log line) in the sign-off table at the end. Stop at any failed **STOP** item.

Production baseline (owner-reported, 2026-12-09): Policy Trackr `improved-exp` `95d5f75`. The web app shows the admin API Quota tab. The worker, scheduled refresh and cron are live, and quotas are respected. Paths below follow the `improved-exp` layout (`tools/deploy_tracker_vps.sh`, README). Replace them if the server differs.

> [!IMPORTANT]
> All three GitHub repositories are **public**: `legiscan_private`, `local_voter_file_app` and `Grass-engine-universe`. A history scan on 2026-12-09 found no committed secrets and no data files except an empty `voter_data.db` on CivicData's `integration/ciab-adapter-source` branch (0 voter rows, 4 seed tags). Every item marked **PUBLIC** keeps it that way.

## A. Change identity and scope

- [ ] Git identity on the machine making commits matches the owner's required author identity (`git config user.name` = `Matt Callaway`, and `git config user.email` matches the standing machine rule). No placeholder emails.
- [ ] Target repository, branch and base revision are written down. For Policy Trackr, the base is `improved-exp` == `main` code (`95d5f75`; `git diff 95d5f75 main` is docs only).
- [ ] The change's capability IDs are listed (e.g. GE-001, GE-030, GE-031, GE-042), as required by `AGENTS.md` and the [code intelligence standing order](../../CODE_INTELLIGENCE_STANDING_ORDER.md).
- [ ] The diff contains only the intended stage (see 06). No whitespace normalization mixed with behavior changes (audit rule: do the `legiscan_git_sync_update_8_7.py` line-ending fix as an isolated commit).
- [ ] **STOP** if the working tree has uncommitted changes you didn't make.

## B. Confirm what is actually running (read-only on the server)

- [ ] Web app revision: `git -C "$(systemctl show streamlit.service -p WorkingDirectory --value)" rev-parse HEAD` → expect `95d5f75…`.
- [ ] Worker revision: the same command for the worker unit's `WorkingDirectory`. **STOP** and restart the unit if it differs (AUD-0026: the installer restarts only `streamlit.service`).
- [ ] Timer service revision: the same for the scheduled refresh unit (`policy-trackr-bills.service` in the README). Record the `OnCalendar` value.
- [ ] Crontab lines for the service account and root (`crontab -l -u <user>`, `/etc/cron.d/*`), with secrets redacted, saved to the evidence log.
- [ ] Process environment source: `systemctl cat streamlit.service <worker> <timer>` shows `EnvironmentFile=` (README: `/etc/policy-trackr-improved.env`) and any drop-in under `/etc/systemd/system/streamlit.service.d/`.
- [ ] `DATA_DIR` value seen by the live process matches across web, worker and timer (installer expects `/srv/policy-trackr/data`, `deploy_tracker_vps.sh:83`). **STOP** on mismatch: a missing `DATA_DIR` silently creates a second data store and quota count (AUD-0008).
- [ ] Listening address: `ss -ltnp | grep 8501`. If it shows `0.0.0.0`, confirm a firewall or reverse proxy restricts access (AUD-0065).
- [ ] HTTPS: a reverse proxy terminates TLS for the public hostname. Record the proxy config path.
- [ ] Python and packages: `<venv>/bin/python -V` (3.12), `pip freeze` saved, `pip check` clean.
- [ ] Recent job health: the latest rows in `jobs.db.system_jobs` (status, job_type, error_summary) show no stuck RUNNING job older than 12 hours.
- [ ] Quota state: the admin API Quota page or `legiscan_quota.db` summary (sent, limit, reserve, pause) recorded before the change.

## C. Preservation inventory — everything that must survive

| ✓ | Item | Location (`improved-exp` layout) | How to verify it survived |
|---|---|---|---|
| [ ] | Server LegiScan `API_KEY`, `CONGRESS_API_KEY`, `RESEND_*`, `NOTIFICATION_DATABASE_URL` | systemd `EnvironmentFile` (e.g. `/etc/policy-trackr-improved.env`), service drop-ins | `sha256sum` of the file before and after; permissions `0600 root` (or `0640 root:streamlit`); never printed in full |
| [ ] | Streamlit secrets and config | `<release>/.streamlit/secrets.toml`, `config.toml` (copied forward by installer `:106-109`, `:141-143`) | Hash before/after; present in the new release directory |
| [ ] | Accounts and roles; personal LegiScan keys (plain text, AUD-0013) | `DATA_DIR/users.json`, `users.json.lock.sqlite3`, `users.json.login.sqlite3` | Hash; account count unchanged; admin can still sign in |
| [ ] | Legislative corpus | `DATA_DIR/bills.db` (+ `-wal`, `-shm`) | `PRAGMA quick_check`=ok; `PRAGMA user_version`; row counts of `bills`, `roll_calls`, `legislator_votes`, `people`, `people_mapping`, `sessions` |
| [ ] | Job history and queue | `DATA_DIR/jobs.db` (+ `jobs.db.worker-lock`) | Row count; `user_version`; no QUEUED/RUNNING jobs lost |
| [ ] | Staff, roster, service terms | `DATA_DIR/staff.db` | Counts of `legislators`, `member_service_terms`, `staff_roster_snapshots` |
| [ ] | Shared quota | `DATA_DIR/legiscan_quota.db` | Sent count and policy unchanged by install |
| [ ] | Civic tags (derived) | `DATA_DIR/civic_tags.db` | Present; `last_indexed` recorded |
| [ ] | User workspaces, notes, topics, saved views, uploads | `DATA_DIR/users/`, `DATA_DIR/workspaces/` (JSON and `.bill-workspace.sqlite3`, `uploads/`) | File count and total bytes; one known user's notes still visible |
| [ ] | Keyword data and caches | `DATA_DIR/LegiScan_Enhanced_Full_Tracker.csv`, `legiscan_cache.json`, keywords file, status labels | Hashes |
| [ ] | Publication repo | `REPO_DIR` | `git status` clean, remote unchanged |
| [ ] | Notification store (if configured) | PostgreSQL | `pg_dump` taken or confirmed unconfigured |
| [ ] | Systemd units, timers, drop-ins, crontab | `/etc/systemd/system/*`, cron files | Copies in the backup set |
| [ ] | Reverse proxy / TLS config | proxy config path | Copy in the backup set |
| [ ] | Previous release directory | `/srv/policy-trackr-improved-exp-<sha>` or the current `WorkingDirectory` | Not deleted until the next release is accepted |

## D. Backup (cold, complete, off-host)

- [ ] Announce a maintenance window. Pause writers: `systemctl stop` the timer, the worker and `streamlit.service`. Disable cron entries that write to `DATA_DIR`.
- [ ] Confirm nothing has `DATA_DIR` open (`lsof +D "$DATA_DIR"` is empty).
- [ ] Archive `DATA_DIR` including hidden files and SQLite WAL/SHM files, the environment file(s), `.streamlit/`, unit files, crontab and proxy config: `tar --xattrs -cpzf backup-<date>.tgz …`.
- [ ] Record `sha256sum` of the archive and a per-file manifest (`find "$DATA_DIR" -type f -exec sha256sum {} +`).
- [ ] Encrypt the archive and copy it off-host. Restrict who can read it: it contains password hashes, personal API keys and private notes.
- [ ] Record the release commit and `pip freeze` with the backup.
- [ ] Restart the previous services. Confirm health (`curl -fsS http://127.0.0.1:8501/_stcore/health`) and that the next scheduled refresh is still listed (`systemctl list-timers`).

## E. Restore rehearsal (before any change touches production)

- [ ] Restore the archive to an isolated path on a non-production host or directory.
- [ ] Run `python tools/rehearse_restore.py` (or the documented equivalent) against it. Database signatures and workspace files match the manifest.
- [ ] Start the **current** release on the restored copy with `API_KEY=""`, `LEGISCAN_BACKGROUND_JOBS=0`, notifications unset, bound to `127.0.0.1` on a spare port. App loads; a known user signs in; bills search works; no LegiScan request is attempted.
- [ ] Start the **candidate** release on a second copy the same way. Run the stage's acceptance checks there (section H).
- [ ] Rollback proof: after the candidate has run on the copy (and created `register.db` / applied `jobs.db` v2), start the **current** release again on that same copy. It must still start and read everything. **STOP** if it refuses a schema version.

## F. Secrets handling

- [ ] No secret value appears in Git, commit messages, issue text, documentation, logs, job payloads, error summaries or screenshots. **PUBLIC**
- [ ] New services that must never call LegiScan (municipal worker, register projector UI paths, CivicData) get an environment file **without** `API_KEY`.
- [ ] Guest sessions never load a LegiScan key (07 D5). Verified by test or by the quota count staying unchanged after a guest session.
- [ ] Personal keys in `users.json` stay untouched (encrypting them, AUD-0013, is a separate change).
- [ ] Any `.env`, `secrets.toml`, `*.db`, `*.sqlite*`, `users.json`, `voter*`, `*.xlsx`, `*.csv` with real data is excluded by `.gitignore` in each repo. Policy Trackr has no `.gitignore` (AUD-0064): add one before any new data-producing code lands. **PUBLIC**

## G. Access control preconditions (07 D2, D5)

Complete before any non-public data (CivicData, private finance working material, personal classifications) is reachable on the server.

- [ ] `TRACKER_REGISTRATION_MODE` is not `open`, so the first-account-becomes-admin path (AUD-0006) can't be reached. Verify on the restored copy that public sign-up is hidden.
- [ ] Admin accounts listed and confirmed. At least two admins, or a documented recovery path.
- [ ] Guest scope: guests see only public issue pages. Each of these returns "not permitted" or is absent for a guest: bill text/compare (can spend quota, AUD-0009), Staff Analytics (AUD-0010), API Quota, Email Notifications, finance detail, review queue, personal layers, job controls, CivicData.
- [ ] Every page branch and every function that writes data checks the tier on the server (`require(tier)`). Hiding a menu item does not count.
- [ ] Login throttling is active (`users.json.login.sqlite3`). Note the known lockout weakness (AUD-0011/0012).
- [ ] CivicData (stage 13 only): admin-only; parameterized filters (`core/api.py:74-77, 85-87, 274` fixed); field allowlist (no `raw_data`); export cap and audit log; no external geocoder; source voter-ID uniqueness; fonts served locally.
- [ ] CivicData data load uses **synthetic fixtures first**. Real voter data is loaded only after every item in this section passes and the owner signs off.

## H. Code and test gates (run on a clean checkout of the candidate)

- [ ] `python -m pip install --require-hashes -r requirements.lock` then `pip check`.
- [ ] `python -m unittest discover -s tests -v` with a temp `DATA_DIR` and empty `API_KEY`. Baseline: 78 tests, 1 skipped (PostgreSQL). New tests are added for the stage. Record the exact counts.
- [ ] `python -m ruff check --select F821,F822,F823 .`
- [ ] `python tools/generate_techmap.py --check` (after regenerating if Python files changed).
- [ ] Browser smoke (`tools/smoke_browser.py`) where Playwright is available, or a recorded reason it was skipped.
- [ ] CI runs on the branch being deployed. The workflow currently triggers only on `improved`/`improved-exp` (AUD-0027): deploy from `improved-exp`, or fix the trigger first.
- [ ] **Zero LegiScan calls** for every new path: a test patches `request_budget.admit_legiscan_request` to raise during projection, intake, classification and issue-page rendering. On the restored copy, quota `sent` is unchanged after exercising them.
- [ ] Replay checks for the stage (06 §2): projector twice → identical counts; same upload twice → one document version; identical manual entry twice → no-op; classifier rerun → no duplicates; `cli.py --task civic-tags` leaves register classifications intact.
- [ ] Queue checks (stage 7): existing queue tests green; a municipal job is claimed while a corpus job is RUNNING; the corpus claim order is unchanged (`test_worker_claims_core_refresh_before_queued_optional_work`).
- [ ] Classification layers (07 D3/D6): a personal classification never writes canonical; an admin promotion records `promoted_from_user`; guests and other users can't read someone else's personal layer.
- [ ] Standing-order records updated in the same change: symbol/entry-point index, data dictionary, job registry, techmap, capability ID evidence, handoff note with commands and results.

## I. Database and migration checks

- [ ] New data goes only into new files (`register.db`, `evidence/`, later `finance.db`, `civicdata.db`). `bills.db`, `staff.db`, `civic_tags.db` and `legiscan_quota.db` are opened read-only by new code (grep for writes in the diff).
- [ ] The `jobs.db` migration is additive (v2), appended to `migrate_schema` (`_SCHEMA_V1` edits have no effect, AUD-0071). Old code tolerates the new columns (section E rollback proof).
- [ ] New databases are created with the same migration helper, `PRAGMA journal_mode=WAL` and `foreign_keys=ON`, with file permissions matching `DATA_DIR`.
- [ ] Integrity job: every `source_records(provider='legiscan')` row resolves in `bills.db`.
- [ ] `civicdata.db` has stricter permissions (owner-only) and is excluded from any shared backup that non-admins can read.

## J. Data-set specific checks

**Sonoma snapshot (stage 12)**
- [ ] The input is the pinned package: ZIP SHA-256 `ad68b839…de7ca9`, `sonoma.sqlite` SHA-256 `0b18d2a4…57b570`.
- [ ] Import reads a copy. Never run `build_reader.py` against the source copy (it writes views).
- [ ] Before promotion, the SMART control reproduces from imported rows: 3 periods, 45 rows, 22,197,500¢ itemized, 112,500¢ unitemized, 22,310,000¢ total, 0 unexplained. The 14 Form 497 notices show as excluded pending review.
- [ ] Private workbook URLs, archive members and individual donor details follow the visibility decision (06 Q13) before they are shown.

**Municipal sources (stage 8–9)**
- [ ] VPS preflight report (05 §7) saved: status codes, redirects, media types, hashes for both calendars, detail pages, documents and History pages.
- [ ] Per-source rate limit, page cap and download cap configured. The municipal timer is separate from the legislative timer.
- [ ] A failed scan shows as stale coverage, never as an empty meeting list.

**CivicData (stage 13)**
- [ ] Synthetic fixtures pass (same-name people, re-import, missing fields). Real data import is logged without values.

## K. Installation / cutover

- [ ] Section D backup taken within the same window, and its hash recorded.
- [ ] Install the candidate into a new release directory (installer or documented manual steps). Copy `.streamlit/config.toml` and `secrets.toml` forward with the same owner and mode.
- [ ] Isolated health check of the candidate on `127.0.0.1:<spare port>` with background jobs off passes before switching.
- [ ] Switch **all** units together: `streamlit.service`, the worker, the timer service and any new municipal worker/timer, all pointing at the same release and `DATA_DIR`.
- [ ] Production health: the `_stcore/health` endpoint returns `ok`; an admin signs in; the API Quota tab shows unchanged counts; a guest sees only public pages.
- [ ] `systemctl list-timers` shows the legislative refresh and any new municipal timer with their next run times.

## L. Post-install verification (same day and next scheduled run)

- [ ] Existing user flows: All Bills search, a tracked bill's notes, Topic Inbox, Civic Tags, Daily Review, Hearing Calendar, Legislator Directory.
- [ ] Saved views load (after the AUD-0001 repair stage).
- [ ] The next scheduled refresh completes SUCCESS in `system_jobs`. The quota increases only by that refresh's calls. The civic index rebuilds.
- [ ] New features behave as accepted on the copy. Register counts match the restored-copy run for the same corpus.
- [ ] No errors in `journalctl` for any unit. No secret values in the logs.
- [ ] Evidence log updated with the commit, the time, and who verified each item.

## M. Rollback triggers and steps

**Trigger rollback if** health fails, an admin can't sign in, any preserved item fails its check, the scheduled refresh fails because of the change, quota usage moves on a path that should make zero calls, or private data is visible to a lower tier.

1. Stop all units, including the new ones.
2. Point the units back at the previous release directory (installer `--rollback <dir>` for the web unit, then the worker and timer by hand).
3. If only new files were written: move `register.db`, `evidence/`, `finance.db` and `civicdata.db` aside. Do not delete them.
4. If an existing database was changed (only `jobs.db` v2 is permitted): if the rollback proof in section E passed, leave it in place. Otherwise restore `jobs.db` from the backup with the worker stopped.
5. Restart all units, verify health, and confirm the next timer run is listed.
6. Record the cause and the evidence. Do not retry until the cause is reproduced on a restored copy.

## N. Sign-off

| Section | Verified by | Date/time | Evidence reference | Result |
|---|---|---|---|---|
| A Identity and scope | | | | |
| B Running state | | | | |
| C Preservation inventory | | | | |
| D Backup | | | | |
| E Restore rehearsal | | | | |
| F Secrets | | | | |
| G Access control | | | | |
| H Code and tests | | | | |
| I Databases | | | | |
| J Data sets | | | | |
| K Cutover | | | | |
| L Post-install | | | | |
| M Rollback readiness | | | | |
