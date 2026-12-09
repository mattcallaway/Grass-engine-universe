# 06 — Staged implementation sequence, first vertical slice, open questions

## 1. Staged sequence

Each stage is one small, revertible change set on a branch cut from `improved-exp` (== `main` code). Every stage must keep the 78 existing tests green, pass `ruff --select F821,F822,F823`, regenerate `docs/techmap.json`, and follow the audit's agent rules (temp `DATA_DIR`, no live LegiScan, LF endings, new migrations appended — `10_AGENT_HANDOFF.md:22-28`).

| Stage | Change boundary | Depends on | Compatibility checks | Rollback point | Questions to resolve first |
|---|---|---|---|---|---|
| **0. Baseline and safety** | No product code. Record deployed revision, unit files, `DATA_DIR` inventory; take a quiesced backup; run `tools/rehearse_restore.py` on a copy; fix CI trigger for `main` (RT-F1) | — | Restored copy passes tests; app health on copy | Nothing changed | Q1 deployed revision · Q2 DB paths · Q3 is the worker/timer enabled |
| ~~0b. Upgrade `improved` → `improved-exp`~~ | **Not needed:** production already runs `improved-exp` (07 D7). Stage 0 only confirms that the worker and timer units are on the same commit and restarts them if not. | — | — | — | Q-D7a |
| **1. Ops prerequisites and access tiers** | Deploy script: backup before cutover (AUD-0025), restart worker/timer/municipal units with web (AUD-0026), bind 127.0.0.1 behind proxy (AUD-0065); `TRACKER_REGISTRATION_MODE=admin` (AUD-0006); `TRACKER_GUEST_MODE` default off; server-side `require(tier)` guards (07 D2) | 0 | Deploy rehearsal on a staging copy; guest/user denied on admin pages | Previous release dir printed by installer | Q4 reverse proxy / TLS in place? Q-D2a remove guest entirely? |
| **2. Repair seams we will extend** | AUD-0001 saved views; AUD-0003 cache-miss text crash (no API from shared paths); AUD-0005 stale inline lock | 0 | New AppTest for view load; existing quota tests | Revert commit | — |
| **3. Register store (empty)** | New `register.db` + migrations v1 (sources, source_records, public_actions, issues, issue_memberships, evidence tables, coverage_records); no UI | 0 | App starts with and without `register.db`; existing tests | Delete `register.db`; revert | Q-S1 separate file vs inside `bills.db` |
| **4. Legislative projection (read-only)** | `LegislativeCacheReader` + projector job (corpus lane, runs after refresh, or CLI) writing `public_actions` for CA/US bills (current status by `change_hash`) and roll calls | 3 | Zero-call test (patch `admit_legiscan_request`); replay twice ⇒ identical counts; refresh behavior unchanged (existing refresh tests) | Truncate projected rows; revert | Which sessions are in production corpus (Q5) |
| **5. Issue register UI + two-layer classification** | "Issues" page: combined register with level/jurisdiction/kind/status/date filters, no level boost; canonical `classifications` (admin > auto) + `personal_classifications` per user (07 D3); effective-set filtering and divergence badge | 4 | Bill pages untouched; Topic Inbox/Civic Tags unchanged; civic rebuild does not touch register rows; user overlay never writes canonical | Hide page flag; revert | Q-D3a admin visibility of personal layers; Q-D3b personal issue moves |
| **6. Manual municipal intake** | Universal intake page (upload/link/paste/cited entry) → evidence store → manual `meetings`/`agenda_items`/`public_actions`; classifier bridge; coverage states | 5 | Upload twice ⇒ one version, two source relationships; no-citation entry stays draft; zero LegiScan calls | Feature flag; evidence files retained | Q7 evidence store path and backup |
| **7. Job lanes** | `system_jobs` migration v2 (lane, priority, dedupe_key, not_before), lane-filtered claim, per-lane lock, `job_units`; `cli.py --task municipal-worker` | 3 | Corpus claim SQL unchanged; `test_worker_claims_core_refresh…` and all queue tests green; new test: municipal claim proceeds while corpus job RUNNING | Migration is additive; old code ignores new columns (verify with downgrade test) | Q8 systemd unit for second worker |
| **8. VPS preflight** | Read-only script (05 §7), output to a report file | 0 (any time) | — | — | Q9 publisher terms / allowed client |
| **9. Legistar adapter + cron** | Discovery, meeting, acquisition, extraction jobs for County and Santa Rosa; `municipal-discover` timer every 4 h; per-run caps | 6, 7, 8 | Replay fixture ⇒ no duplicates; same-URL new bytes ⇒ new version; empty-200 ⇒ quarantine; failed scan ⇒ stale coverage | Disable timer; data retained | Q10 backfill window (spec: upcoming + 90 days) |
| **10. Outcomes, named votes (gated), cross-references** | History parsing, consent scope, vote gate per body; exact bill citation → candidate `record_links`; review UI | 9 | Spec fixtures; reused bill number ⇒ candidate; "Pass" only ⇒ votes unavailable | Gate off per body | Q11 reviewer for named-vote publication |
| **11. Roster and terms** (parallel from 3) | `office_seats`, `officeholder_terms`, `identity_links`; seed from `member_service_terms`; import `people_mapping` as candidates | 3 | Name-only never reviewed; term date filter on votes | Revert; table drop | Q12 roster source of truth per body |
| **12. Finance staging (4a–4e)** | Sonoma snapshot importer into staging with snapshot hash; promote reconciled; calculations; Explain This Total | 3, 11 | SMART control 22,310,000¢ reproduced from imported rows; replay ⇒ stable; 497 notices excluded-pending | Drop staging; Reader untouched | Q13 snapshot export contract / visibility of workbook URLs |
| **13. CivicData private integration (decided: online, admin-only)** | `civicdata.db` + admin-only Streamlit page wrapping importer/search/detail; source-ID uniqueness, parameterized filters, field allowlist, capped audited exports, no external geocoder (07 D2) | 1 | Synthetic fixtures; guest/user denial on every CivicData function; no voter fields in shared logs, jobs or model inputs | Separate DB file and page flag | Backup target and encryption |

### Capability IDs per stage

The umbrella repo now has a capability registry ([wishlist](../../roadmaps/Grass_Engine_Functions_Wishlist_Indexed.md), [implementation roadmap](../../roadmaps/Grass_Engine_Wishlist_Implementation_Roadmap.md)) and a [code intelligence standing order](../../CODE_INTELLIGENCE_STANDING_ORDER.md) (added 2026-12-09 at `7cdf0b8`–`3d9d4ab`). Every implementation change references these IDs.

| Stage | Capability IDs | Notes |
|---|---|---|
| 0–2 | — (operations, audit repairs) | Prerequisites for every Wave A ID |
| 3–5 | GE-001 (issue timelines), GE-006 (proposed/adopted/effective dates, current-status slice only) | The two-layer classification (07 D3) belongs to GE-001's membership model |
| 4 | GE-001 | Bill-history events deferred (lossy `bills.history`, 02 F4) |
| 6 | GE-031 (intake desk) | — |
| 7 | GE-030 (visible work queue) | GE-030 says to add workload isolation "only after measuring actual needs". Probe 6 (02 §4) is that measurement: claims block while a corpus job runs, and `enqueue_job` rejects other types. |
| 9–10 | GE-010 (minutes navigable by action), GE-001, GE-031 | Named-vote gate per body |
| 11 | GE-008 (term-aware official profile) | — |
| 12 | GE-014 (campaign finance explorer, Wave B) | Its first slice needs GE-008 |
| 13 | GE-033 (CivicData) | **Conflict:** GE-033 and foundation F8 describe a local-only pilot sending zero voter fields to the shared app. Owner decision D2 moves CivicData online, admin-only. See 07. |
| New small item | GE-042 (in-app capability catalog, Wave A, no prerequisites) | Can run in parallel with stage 3. Read-only page parsing the committed registry. |

## 2. Proposed first vertical slice

**Goal:** In one CEQA issue, show a cached federal action, a cached state action and an independently classified local action, plus a separate documented crossover — with zero LegiScan calls and no duplicates on replay. Covers stages 3–6 (manual intake only; no crawler yet).

### Modules and data paths

```mermaid
flowchart LR
  subgraph Existing["Existing (unchanged)"]
    B[("bills.db")]
    TR["bill_research.topic_match_reason"]
    CT["civic_tags.suggest_civic_topics"]
    WS["bill_workspace (private watch on issue key)"]
  end
  subgraph New["New"]
    P["projector: LegislativeCacheReader"]
    I["intake page (upload / cited entry)"]
    E[("evidence store")]
    R[("register.db")]
    C["classifier bridge"]
    X["citation extractor + review"]
    UIR["Issues page"]
  end
  B -->|read-only| P --> R
  I --> E --> R
  R --> C --> TR
  C --> CT
  C --> R
  R --> X -->|"cache lookup only"| B
  X --> R
  R --> UIR
  WS --> UIR
```

### Fixture records

| Record | Level | Source | Path | Why it is in the CEQA issue | Crossover |
|---|---|---|---|---|---|
| F | Federal | A cached `US` bill whose title/description/subjects match the CEQA rule set (choose from the production corpus; fixture copies the row) | `bills` → projector → `public_actions(kind=bill_status)` | Topic rule match with field evidence | none |
| S | State | A cached `CA` bill amending the California Environmental Quality Act, plus one of its roll calls | `bills`, `roll_calls` → projector | Topic rule match | target of X2 |
| L1 | Local | **County file 2026-0337** (compost facility, CEQA and NEPA review documents) — uploaded staff report PDF + item metadata via intake | intake → evidence store → `agenda_items` → `public_actions(kind=authorization)` | Staff-report span "California Environmental Quality Act"; matcher + civic tag "Environment and public lands" | **none** (must still appear in search, issue, and watch) |
| L2 | Local | A synthetic county resolution taking a position on bill S (clearly labeled fixture, or a real one if found) | intake (cited entry) | Topic match | X2: `resolution_takes_position_on_bill` L2 → S, with exact clause locator and session resolved |

### What stays unchanged for existing users

All bill pages, Topic Inbox, Civic Tags, Daily Review (bill items), Tracked Bills, refresh jobs, quota, notifications. `bills.db`, `civic_tags.db` and `staff.db` are not written. The new Issues page is additive and hidden behind a flag until accepted.

### Proving no duplicates and zero calls

| Check | Method | Pass condition |
|---|---|---|
| Projection replay | Run projector twice on the same `bills.db` | `public_actions`, `source_records`, `issue_memberships` counts identical; no new action versions |
| Bill change | Change `change_hash` on S in the fixture corpus, re-run | Exactly one new action version for S; old version and its citation still resolvable |
| Upload replay | Upload the same L1 PDF twice (once by a second user) | One `document_version` (same sha256), two retrieval/source relationships, one `public_action` |
| Manual entry replay | Submit identical cited entry for L2 twice | Second submission is a no-op (identical-row rule from `add_records.py:21-22`) |
| Classifier retry | Run classification twice; then lock L1 manually and rerun | No duplicate classification rows; lock preserved |
| Civic rebuild | Run `cli.py --task civic-tags` | Register classifications unchanged |
| Zero LegiScan | Patch `request_budget.admit_legiscan_request` to raise during projector, intake, classify, issue page render; also compare `LegiScanQuota.summary()['sent']` before/after | No exception; `sent` unchanged |
| Crossover discipline | Add a negative fixture: same bill number S in a different session; and a thematic-only local item | Different-session citation stays candidate; thematic item gets membership but no link |

## 3. Questions the code cannot answer

| # | Question | Why it matters |
|---|---|---|
| Q1 | Which revision is deployed on the VPS (web **and** worker/timer)? Runbook last saw `221f279`; installer allows any `improved-exp` commit. | Baseline for compatibility; AUD-0026 means units may differ |
| Q2 | Actual `DATA_DIR` file list and sizes (`bills.db`, `jobs.db`, `staff.db`, `civic_tags.db`, quota, user dirs) | Backup scope, projection cost |
| ~~Q3~~ | **Resolved (D4):** scheduled refresh and cron jobs run unattended; quotas respected | Treat timer and worker as live writers |
| Q4 | Is there a reverse proxy with TLS in front of `0.0.0.0:8501`? | Exposure before adding private data |
| Q5 | Which sessions/jurisdictions are in the production corpus and how complete are roll calls? | Register coverage statement |
| ~~Q6~~ | **Resolved (D3):** admins decide canonical; users keep personal classifications | See 07 D3 |
| Q7 | Evidence store location, retention and off-host backup | Immutable citations need durable bytes |
| Q8 | May a second long-running worker unit run on the VPS (CPU/RAM budget for OCR)? | Lane isolation |
| Q9 | Can the VPS reach Legistar/Granicus pages, and is automated access acceptable to the publishers? | Adapter choice vs manual intake |
| Q10 | Backfill depth for County and Santa Rosa | Job volume and coverage denominators |
| Q11 | Who signs off named-vote publication per body (checkpoint 2b)? | Gate ownership |
| Q12 | Authoritative roster source per body and who maintains terms | Person-to-office backbone |
| Q13 | Which Sonoma fields/URLs may appear in the shared app (private workbook links, archive members)? | Visibility on finance evidence |
| ~~Q-S1~~ | **Resolved (D1):** separate databases | — |
| ~~Q-C1~~ | **Resolved (D2):** online private server, admin-only sensitive areas | Supersedes Expanded plan §5 |
