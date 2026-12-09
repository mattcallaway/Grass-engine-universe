# Code intelligence standing order

Use this reference whenever code is written, reviewed, merged, or pushed for Grass Engine Universe. Keep the changed code and the maps that explain it in step. A later maintainer should be able to find a capability, trace its execution, understand what it reads and writes, and verify a change without reconstructing the project from scratch.

This order applies to first-party changes in the umbrella repository and to Grass Engine work in Policy Trackr, Sonoma Reader, CivicData, and municipal adapters. Follow the repository’s own instructions and the scope authorized for the change. Maintain the affected sections and regenerate existing indexes as needed. A narrowly scoped change needs narrowly scoped documentation.

## Start from the actual execution path

1. Identify the target repository, branch, base revision, existing worktree changes, and relevant deployment mode. Preserve user changes. Verify the live revision separately when a claim depends on production.
2. Read the repository’s instructions and README, then the relevant atlas, dictionary, roadmap entry, audit finding and tests. Begin with the [application atlas](01_Application_Atlas.md), the [current roadmap](../ROADMAP.md), and the [Policy Trackr techmap](https://github.com/mattcallaway/legiscan_private/tree/main/docs/techmap) where applicable. Record which artifacts are historical snapshots.
3. Trace the normal entry point to its callers, callees, reads, writes and user-visible result. Include dynamic paths such as Streamlit callbacks, CLI commands, cron jobs, worker dispatch, JavaScript bridges, SQL views and plugin or configuration registration. A static reference search is the start of this trace.
4. Determine what existing behavior must continue to work, what the task changes, and how to verify both. Use the existing implementation and documented contracts as the basis. Capture conflicting assumptions or unresolved deployment questions with the issue. Continue independently where the unknown does not affect correctness.

## Keep these records current

| Record | What to index or update |
|---|---|
| **Source inventory and symbol index** | Own-code files and modules, functions, methods, classes, types, public constants and declared entry points. Record qualified name, kind, path, locator, visible signature and owning subsystem. Index private symbols by generation where supported. Add hand-written contracts for integration seams and public behavior. Distinguish first-party, generated, vendored, fixtures and historical material. |
| **Module and architecture atlas** | Module responsibilities, execution boundaries, trusted data flows and direction of dependencies. For a changed entry point, record its path through service, store, worker and user-visible result. Update a diagram when it helps a maintainer trace the changed flow. |
| **Route, event and job registry** | HTTP routes, app views, navigation keys, CLI and import entry points, background job kinds, schedules, event producers and consumers. Record caller, handler, input, output, required role or scope, writes, failure paths, retry and idempotency expectations. |
| **Data dictionary and schema map** | Owned databases, tables, columns, keys, indexes, views, migrations, units, nullability, enums, source namespaces and field mappings. Show source-of-truth ownership, meaning of missing values, authorization boundary and where a schema or calculation changes. |
| **Terminology dictionary** | Canonical product and domain terms, source spellings, legacy aliases and definitions. Link the term to its schema, feature or symbol where useful. Disambiguate terms such as agenda item, motion, outcome, roll call, match, verified zero and campaign receipt. |
| **Feature and roadmap index** | Stable capability ID where one exists, or a durable issue/task reference, with implementation entry, evidence, dependencies, status, enabled scope and known gaps. Link to [the capability registry](roadmaps/Grass_Engine_Functions_Wishlist_Indexed.md) and its [living catalog rules](roadmaps/Grass_Engine_Wishlist_Implementation_Roadmap.md#living-document-contract). |
| **Operational and integration notes** | Relevant config names and defaults, external sources, schedules, data paths, failure recovery, compatibility, rollout, restore and rollback. Index decision records where a change establishes or reverses a significant design choice. Keep secret values, voter records and unpublished source material out of committed documentation and examples. |

Prefer native locations in each repo. Policy Trackr already has `docs/TECHMAP.md`, `docs/techmap.json`, a module atlas and a data dictionary. At the inspected revision, `python tools/generate_techmap.py` regenerates the JSON and `python tools/generate_techmap.py --check` checks it. Use the current repository’s documented commands. Existing discovery TSVs and audit reports are revision-bound evidence. Link to the current index and retain the snapshot date rather than silently presenting old maps as current.

If an affected repo lacks an index, add the smallest durable record for the affected surface and link it from the repo’s entry documentation. Use a generated symbol inventory as it becomes practical. Store each description once, link to it from other records, and expose it in the app Capability Catalog where applicable.

### Contract record for a changed seam

Capture the following in the owning atlas, interface doc or existing machine-readable inventory. Use concrete names and examples with authorized fixtures.

| Field | What a future maintainer needs |
|---|---|
| Identity | Repo, reliable source locator, qualified symbol or entry key, feature or issue ID. Use pinned revisions for historical evidence, and current relative paths for living documentation. |
| Called by and calls | Direct callers and dynamic entry points, dependencies, data stores, external services and downstream consumers. Mark links inferred by inspection separately from paths verified at runtime. |
| Inputs and outputs | Required fields, types, units, ID namespace, optional or missing values, ordering and result or error semantics. |
| Ownership and side effects | What can write, transaction boundary, permissions, retries, duplicate prevention and what a failed or partial run leaves behind. |
| Compatibility and verification | Existing behavior to preserve, supported aliases and versions, affected consumers, fixture or command, actual result, and any remaining gap. |

## Update the record in the same change

- For code additions or removals, update the symbol and entry-point inventory. When a symbol or route is renamed, check indirect callers, record the old-to-new mapping, and document any compatibility window. Move index links with the implementation.
- For schema, parser, or data contract changes, update the dictionary, source-to-target mapping, migration order, and handling for existing records. For writes and scheduled jobs, verify replay, interruption and recovery where relevant. Record how to reproduce prior evidence or reviewed totals.
- For cross-repository work, name the source repo and revision, adapter or contract version, consuming entry points, ownership and rollout order. Keep scoped wiring changes reviewable. Update each affected repo’s native index as part of its authorized change. Link coordinated changes from the umbrella record.
- For product behavior, update its durable feature or task record and user-facing docs where behavior changes. Connect shipped views and jobs to the relevant capability ID. Record deployment availability and data coverage independently. Use real acceptance evidence before promoting a capability to Live.
- For an unresolved defect or missing proof, record scope, evidence, impact, confidence and the next verification step in the existing issue or progress record. Keep statuses such as verified, implemented but unverified, disabled and unknown precise. A feature can be working in one environment or municipality and incomplete in another.

## Before review, merge, or push

- [ ] The intended repository, branch and change scope are clear. The diff preserves unrelated changes.
- [ ] Changed symbols and executable entry points appear in the appropriate indexes. Removed or renamed items have updated references, redirects or documented successors as applicable.
- [ ] Affected caller contracts, schemas, views, configs, migrations, terminology and feature IDs link to their owning records. Unaffected surfaces need no duplicate documentation.
- [ ] Existing relevant tests and checks were run where feasible. Record exact commands and outcomes, including failures, skips, environment limitations and what was inspected only. Add targeted regression coverage when required or when the existing suite would miss a material regression.
- [ ] Evidence, data integrity, access and failure paths affected by the change were checked. A failed fetch or incomplete import remains distinguishable from a verified empty result. Deployment or migration steps include compatibility, rollback and restore details when relevant.
- [ ] Existing generator and link checks pass where available. Verify that generated output matches the intended code and that no stale paths or duplicate stable IDs remain. Track any unresolved exception with a reason and owner before calling the affected path verified.

Keep the implementation and its documentation updates in the same change set whenever possible. For a coordinated rollout, keep a linked record of each compatible revision, deployment dependency and verification result. The standing order guides review today; enforce automated drift checks through the repo’s normal CI once corresponding tooling is in place.

## Handoff record

In the PR or existing change log, record the feature or issue ID, branch and base revision, code entry points that changed, updated indexes or docs, test commands and results, compatibility or migration notes, known blockers, and the next action if work is incomplete. For an interrupted change, record completed and pending work against a commit or branch so the next maintainer can resume from the same evidence.

Keep dated audit evidence separate from evolving instructions and current maps. Future audits should be able to reconstruct what changed from these regular records and focus on the code that needs deeper examination.
