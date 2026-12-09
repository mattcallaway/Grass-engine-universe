# 07 — Owner decisions (2026-12-09) and resulting design updates

These decisions supersede the matching open questions in [06](06_Staged_Plan_First_Slice_and_Questions.md#3-questions-the-code-cannot-answer) and the CivicData options in [03 §6](03_Schema_and_ID_Crosswalk.md#6-civicdata-private-boundary).

| # | Decision | Resolves | Supersedes |
|---|---|---|---|
| D1 | New data lives in **separate databases** so rollback is preserved | Q-S1 | — |
| D2 | **Everything runs online on the private server**, including CivicData. Guest login is removed, or guests (and every non-top-level user) are kept out of sensitive areas. | Q-C1 (Option B) | Expanded plan §5 "local companion, nothing syncs back"; Universe README "CivicData outside the first release" |
| D3 | **Admins have final say** on shared classification. Other users may classify records their own way in their own accounts. The admin or automatic classification stays attached to the record. Users work with the data through their preferred classification. | Q6 (partly) | Ingestion design §3 "workspace-wide classifications" as the only layer |
| D4 | Scheduled refresh is enabled, cron jobs run unattended, and quotas are respected | Q3 | — |
| D5 | Guest login stays, limited to **public issue pages only** | Q-D2a | — |
| D6 | Admins **can see** users' personal classifications and may promote them to canonical | Q-D3a | — |
| D7 | Production runs **`improved-exp` (`95d5f75`)**. The owner sees the admin **API Quota** tab, which was added only in that commit, so the deployed code matches the analyzed code. Workers are live. **The API-key file and every existing database must be preserved.** | Q1 (owner-reported; confirm with `git rev-parse HEAD`) | Earlier note in this file that production was `improved` (withdrawn) |

## D1 — Store layout

| File in `DATA_DIR` | Owner | Contents | Rollback |
|---|---|---|---|
| `bills.db`, `staff.db`, `civic_tags.db`, `legiscan_quota.db` | Existing code | Unchanged | — |
| `jobs.db` | Existing + lanes | Additive migration v2 only (`lane`, `priority`, `dedupe_key`, `not_before`); old code ignores new columns | Downgrade test required before release; take a backup first |
| `register.db` | New | Issue register, municipal records, classifications, identities, terms, coverage | Stop the new units and move the file aside; the app runs as today |
| `evidence/` | New | Content-addressed documents | Kept as an archive (read-only) |
| `finance.db` | New (stage 12) | Sonoma staging and promoted finance | Same as `register.db` |
| `civicdata.db` | New (stage 13) | Private voter records, lists, match decisions, private audit log | Separate file with stricter permissions and separate encrypted backups; never attached to the other databases |

Cross-file references use provider-namespaced keys and are checked by a scheduled integrity job instead of SQLite foreign keys.

## D2 — Online private deployment and access tiers

**What the code supports today** (`auth.py`): roles `admin` and `user` (`:351-361`), a session-only `guest` role (`:279-291`), and a registration mode from `TRACKER_REGISTRATION_MODE` = `open` (default) / admin-only / `disabled` (`:164-185`). The first account created through open sign-up becomes admin (`:207`, AUD-0006). The guest button is always shown (`:388-395`), and nothing turns it off. Guests use the shared server API key and quota (AUD-0009) and can see Staff Analytics (AUD-0010).

**Proposed tiers** (one new setting, and checks enforced on the server, not only hidden in the UI):

| Tier | Who | Can see | Can change |
|---|---|---|---|
| `guest` (off by default; `TRACKER_GUEST_MODE=off`) | Optional public visitor | Only if enabled: public register views. No finance detail, no CivicData, no admin pages, no LegiScan-spending actions | Nothing |
| `user` | Researchers | Register, bills, municipal evidence, finance views; their own personal classification layer | Their own classifications, notes, watches, saved views; uploads and manual entries go to review |
| `admin` (highest level) | Owner and designated leads | Everything, including CivicData and its exports, audit logs, job and quota controls | Canonical classifications, crossovers, identity links, named-vote publication, finance treatments, user management |

**Where checks go:**
- One `require(tier)` guard at the top of each page branch in `legiscan_git_sync_update_8_7.py` (the `app_mode` dispatch, `:1991` onward). It is applied again inside every function that writes data or touches a sensitive store, so a hidden menu item is never the only protection.
- CivicData functions run only behind `require('admin')`. This covers reads, search, record detail, exports, imports, deletes and background jobs.
- Each CivicData access writes an audit row (who, when, action, filter summary, row count) without any voter values.

**Prerequisites before any voter record goes on the server:**
1. Set `TRACKER_REGISTRATION_MODE=admin` and confirm the first-admin path cannot be triggered again (AUD-0006).
2. Turn guest mode off, or restrict it as above (AUD-0009, AUD-0010).
3. Put HTTPS in front of the app through a reverse proxy, with Streamlit bound to `127.0.0.1` (AUD-0065).
4. In CivicData: parameterize the SQL built from screen input (`core/api.py:74-77, 85-87, 274`), add a field allowlist so record detail stops returning `raw_data`, cap exports, remove the `print` and `traceback` logging, and serve fonts locally.
5. Add a source voter-ID column with uniqueness and a file hash so re-imports stop duplicating rows.
6. No external geocoder, so addresses are never sent out (the `feature/canvass-map` branch posts them to the U.S. Census geocoder).
7. Encrypted off-host backup of `civicdata.db`, with access limited to admins.

The pywebview desktop bridge is retired for the server version. `core/importer.py` and the search/detail logic are wrapped as a module behind an admin-only Streamlit page.

## D3 — Two classification layers

```mermaid
flowchart TD
  T["Record version (bill, local action, document span)"] --> A["Automatic suggestions (Topic rules, civic dictionary, later model)"]
  T --> AD["Admin decision: accept / reject / assign / lock"]
  A --> CAN["Canonical classification (stored with the record)"]
  AD --> CAN
  T --> U["Personal classification (one per user)"]
  CAN --> EFF["What a user sees: their personal value if set, otherwise canonical"]
  U --> EFF
```

| Rule | Behavior |
|---|---|
| Canonical precedence | Admin lock > admin decision > automatic. Automatic reruns never replace an admin decision. A rejected suggestion stays suppressed until the source version changes. |
| Personal layer | `personal_classifications(user_id, target_type, target_id, target_version, label_id, state ∈ {added, removed}, note, created_at)`. It only ever adds to or removes from the canonical set for that user and never writes canonical rows. |
| What users see | Register filters, issue views, saved views, watches and personal exports use the user's effective set. A badge marks every record where the user differs from canonical, with a toggle for "show canonical". |
| Shared outputs | Shared exports, public pages, evidence packets, alerts to other people, and counts on shared dashboards always use canonical values and say so. |
| When an admin changes canonical | Personal values are kept. Users who differed are shown "canonical changed since you classified". |
| New source version | Personal values stay tied to the version they were made on and are marked "made on an earlier version". Nothing is silently carried forward or deleted. |
| Not covered by personal classification | Named votes, identity links, crossovers asserting a relationship, and finance counting treatments are evidence decisions. Personal labels cannot change them. Users can still filter, annotate and build personal views on top. |
| Existing Topic Inbox and private tags | These already work as a personal layer (per-user `saved_topics.json`, "My tags"). They map into `personal_classifications` as rule-based personal suggestions. Civic tags map to automatic canonical suggestions. |

Code impact: `build_review_queue` gains the typed target key (already planned). `render_bill_page` keeps its two existing columns, "Civic tags" (now showing canonical) and "My tags" (now showing the effective personal set).

## D4 — Scheduled work already running

| Consequence | Action |
|---|---|
| The legislative timer (`scheduled-refresh`) and queue worker are live, unattended | Treat them as production writers: quiesce them for the stage-0 backup, and never run migrations on `bills.db` |
| Quota is enforced through `admit_legiscan_request` | Municipal, register and CivicData units run without a LegiScan key. The zero-call test plus an unchanged quota "sent" count are release gates. |
| Deploy script restarts only `streamlit.service` (AUD-0026) | Restart the worker, the timer service and the new municipal units together on every release, or the web app and workers will run different code against the new databases |
| Scheduled refresh runs inline and holds the shared corpus job lock while it works | The municipal lane has its own lock and never waits on it. The register projection runs after refresh as a separate step. |

## D5 — Guest scope

Guests see only the public issue pages: canonical classifications, public evidence, sourced crossovers. They do not see bill research pages that can spend LegiScan calls (AUD-0009), Staff Analytics (AUD-0010), finance detail, personal layers, the review queue, job controls or CivicData. Guest sessions never load a LegiScan key (`_effective_api_key` in `legiscan_git_sync_update_8_7.py` falls back to the server key today). Public pages read `register.db` only.

## D6 — Admin view of personal classifications

- Admins get a "Disagreements" review view: records where one or more users' personal sets differ from canonical, with who, what and when.
- Promoting a personal label writes a canonical `review_decisions` row that records the source as `promoted_from_user=<id>`. The user's personal row is kept.
- Users are told on the classification form that admins can see personal classifications.
- Guests and other users never see someone else's personal layer.

## D7 — Production is `improved-exp` (`95d5f75`)

The API Quota page (`tracker_pages.render_legiscan_quota`, `legiscan_quota.py`) first appears in `95d5f75` (`git log --diff-filter=A -- legiscan_quota.py`). If the tab is visible, the web app is running the analyzed code. The discovery findings, tests and probes therefore apply directly. **No upgrade stage is needed.**

What this means:
1. Scheduled refresh is most likely `cli.py --task scheduled-refresh --states CA,US` on a timer (README `policy-trackr-bills.timer`, environment file `/etc/policy-trackr-improved.env`). Quota is the shared monthly limit with a reserve kept for core syncs.
2. The installer `tools/deploy_tracker_vps.sh` matches this layout: `streamlit.service`, `/srv/policy-trackr`, `DATA_DIR=/srv/policy-trackr/data`. It also copies `.streamlit/secrets.toml` and `config.toml` into each new release. Future releases can use it once the backup step (AUD-0025) and restarting all units (AUD-0026) are added. Until then, take a manual backup and restart the worker and timer units by hand.
3. Confirm before stage 0: the web app, the worker and the timer service all run `95d5f75`. Per AUD-0026, the worker and timer may still be on older code if they were never restarted after a deploy.

### Preservation manifest (must survive every stage)

| Item | Where it lives (`improved-exp` layout) | Handling |
|---|---|---|
| Server LegiScan key (`API_KEY`), optional `CONGRESS_API_KEY`, `RESEND_*`, `NOTIFICATION_DATABASE_URL` | systemd environment file (README: `/etc/policy-trackr-improved.env`) and/or the service drop-in; possibly `.streamlit/secrets.toml` in the release folder (copied by the installer at `:141-143`) | Never copied into Git, logs or the new databases. Backed up root-only (`0600`). New units reference the **same** environment file, except the municipal and CivicData units, which get one **without** `API_KEY`. |
| Personal LegiScan keys | `DATA_DIR/users.json` (plain text, AUD-0013) | Preserved as is |
| Accounts and login state | `DATA_DIR/users.json`, `.lock.sqlite3`, `.login.sqlite3` | Preserved; role tiers added without rewriting accounts |
| Corpus | `DATA_DIR/bills.db` (+ `-wal`, `-shm`) | Read-only to new code; cold backup before every release |
| Jobs | `DATA_DIR/jobs.db` | Additive migration v2 only, after backup |
| Staff, roster and terms | `DATA_DIR/staff.db` | Read-only to new code |
| Quota | `DATA_DIR/legiscan_quota.db` | Untouched. New code never reserves quota. |
| Civic tags | `DATA_DIR/civic_tags.db` | Untouched (derived, rebuilt by refresh) |
| User workspaces | `DATA_DIR/users/`, `DATA_DIR/workspaces/`, uploads | Preserved |
| Keyword CSV, cache, publication repo | `DATA_DIR`, `REPO_DIR` | Preserved |
| Streamlit config | `<release>/.streamlit/config.toml`, `secrets.toml` | Preserved; the installer copies them forward |
| Notification database | PostgreSQL, if configured | Untouched |

Backup procedure: stop the web app, worker and timer writers. Copy `DATA_DIR` including hidden files and WAL files, plus the environment file(s) and `.streamlit/`, root-only and off-host. Record the commit and installed packages. Restore with `tools/rehearse_restore.py` onto a test path and run the app there with `API_KEY` empty before any change touches production.

## Effect on the capability registry (added after the umbrella repo's 2026-12-09 updates)

- **GE-033 "A local CivicData companion"** and foundation **F8** say voter records and matches stay in an authorized local setting and that zero voter fields or match results reach the shared app. D2 supersedes this for this deployment: CivicData runs on the private server in its own `civicdata.db`, admin-only. The GE-033 roadmap entry now carries a note pointing here. Its ID and wave are unchanged until the registry owner rescopes it. The intent behind GE-033 still holds and becomes the acceptance check: no voter fields reach shared tables, logs, job payloads or model inputs, and non-admins get nothing.
- **GE-030** limits workload isolation to measured need; probe 6 in 02 §4 is that measurement.
- **GE-042** (capability catalog, Wave A, no prerequisites) is added to the staged plan as a parallel small item.
- The standing order requires symbol, route/job and data-dictionary records in the same change. Checklist 08 §H includes this.

## Still open

| # | Question |
|---|---|
| Q1/Q2 | Deployed revision of the web app and of each worker/timer unit; `DATA_DIR` file list |
| Q4 | Is HTTPS already terminated by a reverse proxy? |
| Q-D7a | Confirm web, worker and timer units all run `95d5f75` (`git rev-parse HEAD` in each WorkingDirectory) |
| Q-D7c | Service unit names, working directory, `DATA_DIR` path and environment-file path |
| Q-D3b | Should users be able to move a record into or out of an issue in their personal view? (Proposed: yes, as a personal classification; shared issue counts stay canonical.) |
| Q7/Q8 | Evidence store path, backup target, and capacity for a second worker |
