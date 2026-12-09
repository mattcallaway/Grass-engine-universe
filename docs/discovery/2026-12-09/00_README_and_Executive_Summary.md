# Grass Engine Universe — code discovery and schema mapping (handoff)

> [!NOTE]
> This is a **dated discovery snapshot** (2026-12-09), kept as revision-bound evidence under the [code intelligence standing order](../../CODE_INTELLIGENCE_STANDING_ORDER.md). Line references are pinned to the revisions below. Current plans of record remain the [roadmap](../../../ROADMAP.md) and the [capability registry](../../roadmaps/Grass_Engine_Functions_Wishlist_Indexed.md).

Discovery pass, 2026-12-09. Read-only against the application repos and server: no implementation, migration, deployment or production data change. Only these documents were committed, to the umbrella repo. Revisions: Universe plans `e9b3ce0`, rechecked at `3d9d4ab`; Policy Trackr `fcd557a` (code identical to `improved-exp` `95d5f75`, which the owner reports as deployed); CivicData `14ff094`; Sonoma Reader Sebastopol package SHA-256 `ad68b839…` (matches the plan's pinned input).

| Deliverable | File |
|---|---|
| 1. Executive summary | this file |
| 2. Revision and source inventory, contradictions, access gaps | [01_Revision_and_Source_Inventory.md](01_Revision_and_Source_Inventory.md) |
| 3. Caller/callee map and function contracts | [02_Caller_Callee_Map_and_Contracts.md](02_Caller_Callee_Map_and_Contracts.md) |
| 4. Schema and ID crosswalk, ownership, access boundary, SMART trace | [03_Schema_and_ID_Crosswalk.md](03_Schema_and_ID_Crosswalk.md) + [field_crosswalk.tsv](field_crosswalk.tsv) |
| 5. Build/reuse matrix | [04_Build_Reuse_Matrix.md](04_Build_Reuse_Matrix.md) |
| Municipal build specification | [05_Municipal_Engine_Build_Spec.md](05_Municipal_Engine_Build_Spec.md) |
| 6–8. Staged plan, first vertical slice, open questions | [06_Staged_Plan_First_Slice_and_Questions.md](06_Staged_Plan_First_Slice_and_Questions.md) |
| Owner decisions D1–D7 and design updates | [07_Owner_Decisions_and_Design_Updates.md](07_Owner_Decisions_and_Design_Updates.md) |
| Pre-upload and pre-installation checklist | [08_Preinstall_Verification_Checklist.md](08_Preinstall_Verification_Checklist.md) |
| Reproducible probes (temp dirs / read-only) | [probes/](probes/) |

## Executive summary

**Merge strategy.** Keep Policy Trackr as the application and its `bills.db` as the untouched legislative cache. Add a separate `register.db` for the shared issue register, evidence and municipal records, written only by new code. Project cached CA/US bills and roll calls into the register read-only. Reuse the topic matcher and civic dictionary on any record through a small adapter. Run municipal work in a second job lane with its own worker process that never holds a LegiScan key. Import Sonoma finance later as a pinned, staged snapshot, using the Reader's own control views as the regression oracle. Keep CivicData in a separate private store under either boundary option.

**Verified reuse.**
- Topic Inbox matching (`bill_research.topic_match_reason`), private auto-tags and civic tag suggestions read only `title`, `description` and `subjects`. A probe showed they work on a municipal item with no bill ID. A CEQA staff-report excerpt produced `ceqa (Title) | environmental quality act (Summary)` and the civic tag "Environment and public lands".
- The job table's lease, heartbeat, fencing and one-retry recovery, plus the `sqlite_schema.migrate_schema` helper, are tested (78 tests pass; 1 Postgres test skipped).
- Every active LegiScan request goes through `request_budget.admit_legiscan_request`. That gives one clean seam to prove zero API calls.
- Per-user workspace storage accepts any string key, so private notes and watches can attach to local records without a schema change.
- In Sonoma, the SMART Measure B control reproduces from the snapshot to the cent: 45 itemized rows, 22,197,500¢ itemized, 112,500¢ unitemized and 22,310,000¢ total, with 0 unexplained. The Reader's content-addressed observation IDs, exact filed-key matching and treatment vocabulary carry over directly.

**Largest incompatibilities.**
1. **The queue has one lane.** `enqueue_job` rejects any type outside five corpus types. `claim_next_job` returns nothing while any corpus job is running, so municipal work and legislative refresh would block each other. The fix is an additive lane column, a lane-filtered claim and a lock per lane. The corpus claim SQL stays as it is.
2. **Classification storage assumes bills.** `civic_tags.db` uses the key `(tag, bill_id INTEGER)` and is deleted and rebuilt from `bills` on every refresh (a probe confirmed a foreign row is wiped). Topic Inbox state is private per-user JSON whose "seen" lists hold bill IDs. `build_review_queue` raises `KeyError 'bill_id'`. There are no taxonomy versions, review decisions or locks. A new versioned classification store is required.
3. **The legislative cache is lossy and overwritten in place.** Bill history is flattened to a string, raw JSON is discarded, only the latest text ID is kept, and person party/district are overwritten. The register has to snapshot what it cites, and bill-history events wait until raw JSON is kept.
4. **Identity rules conflict with existing code.** `people_mapping` labels a name + jurisdiction match "Verified", and profile votes fall back to a unique full-name match. Under the owner rule these import as *candidates* only. Dated local terms do not exist anywhere. `member_service_terms` covers only CA/US chambers.
5. **Sonoma treatments are free text.** `count_status` has 61 values that mix decisions with notes, and the reconciliation SQL hard-codes one committee and election. The SMART control is reconciled export-to-export, and the original PDFs are not verified. 14 Form 497 notices in the same window are unlinked (13 have one plausible Schedule A candidate). They are correctly excluded, but Explain This Total must show them.
6. **CivicData cannot deduplicate or establish identity.** It has no source voter-ID column, so re-importing a file doubles the rows (probe). It returns the full raw record. It interpolates client-supplied keys into SQL JSON paths. It has no authentication. That is acceptable on a single-user desktop, but unsafe in any networked app until fixed.
7. **Some seams we extend are already broken or risky.** Loading a saved view crashes (AUD-0001). Shared text views can spend API calls (AUD-0003). Sign-up is open and the first account becomes admin (AUD-0006). Deploys restart only the web unit (AUD-0026). Streamlit binds to `0.0.0.0` (AUD-0065).

**True build-from-scratch work.** The register schema and search; the evidence store with document versions and locators; the source registry, Legistar adapter and Granicus discovery; VPS preflight; meeting, item, motion and vote normalization with a named-vote gate per body; the universal intake page and coverage queue with record-level recovery; versioned classifications with review; typed cross-references; office seats, dated terms and reviewed identity links; finance staging, transaction matching, calculations and Explain This Total. **No municipal code exists to reuse.** The legacy WordPress calendar importer was not found.

## Discovery handoff

**State of the evidence.** Everything above is grounded in current source, the pinned Sonoma snapshot and executed probes. The VPS deployment, live portal access and production data sizes are **not verified** (01 §6). The older Universe atlas describes the April revision `8317430` and is stale on tests, CI and the CLI import (contradiction C1).

**Owner decisions recorded 2026-12-09** (see 07): separate databases; fully online private server with sensitive areas admin-only; guests limited to public issue pages; admin/automatic canonical classification plus personal user classifications that admins can see and promote; scheduled refresh and cron already live with quotas enforced; production runs `improved-exp`. The list below is the original set; items 1–4 are resolved or owner-reported.

**Decisions needed before implementation** (06 §3):
1. Q-S1: separate `register.db`, or new tables inside `bills.db`?
2. Q-C1: CivicData Option A (local) or Option B (authenticated private integration)? Option B changes the Expanded plan's "nothing syncs back" rule.
3. Q6/Q11: reviewer roles for shared classifications, crossovers, identities and named-vote publication.
4. Q1–Q3: deployed revision, data paths, and whether the worker and timer run.

**Recommended first move once approved:** stages 0–2 (baseline backup and restore drill, deploy safety, repairs to the seams we extend). Then the vertical slice in 06 §2: cached federal and state actions plus County file 2026-0337 entered manually into one CEQA issue, with a separate reviewed resolution-to-bill crossover. Each step has replay and zero-call checks.

**Local artifacts to be aware of.**
- All three GitHub repositories are public. A history scan found no committed secrets or data, apart from an empty `voter_data.db` on one CivicData branch.
- `GrassRootsEngine/_discovery/` holds read-only clones, a test venv and `sonoma_sebastopol_ro/`. That last folder is an extracted copy of the private Sonoma package, with `sources/` excluded. It is not a Git repository. Delete it when it is no longer needed, or keep it as the fixture source for stage 12.
- The audit outputs here use aggregates, committee IDs and synthetic examples only. They contain no voter data, and no donor names beyond what the plans already publish.
