# Grass Engine Universe
## Wishlist implementation roadmap

This roadmap makes the [indexed wishlist](Grass_Engine_Functions_Wishlist_Indexed.md) actionable. Entries can refer to earlier or same-wave capabilities. The explicit prerequisites establish build order. Wave letters are sequencing guidance, not dates or release promises. The [first-release roadmap](https://github.com/mattcallaway/Grass-engine-universe/blob/main/ROADMAP.md) remains the scope and checkpoint reference for the current build.

## Delivery waves

| Wave | Outcome | Entry and exit checks |
|---|---|---|
| **A — Evidence foundation** | One issue register, a sourced roster, actions and votes where verified, visible intake, and a first Capability Catalog. | Reuse cached bills and the existing worker. Connect one stand-alone local action and one separate verified crossover. A failed source is visible and can be recovered by manual entry or upload. |
| **B — Research and monitoring** | Finance explorer, watches, review tasks, issue comparisons and private research cases. | Reconcile the finance baseline, explain each reviewed amount, preserve corrections, and demonstrate independent users can retrieve evidence or continue a case. |
| **C — Deeper integrations** | Implementation tracking, dated geography, organization histories, evidence packs, role-specific custom views and a local companion pilot. | Ship only after the corresponding source and access checks in each path. Regular tasks still work if advanced enrichment is delayed. |
| **D — Exploratory systems** | Similarity-based regional detection, scenario planning, historical exports and more capable research assistance. | Use bounded prototypes with a comparison set and measured value. Label scenario or suggestion results explicitly. Promote a prototype after source, scope, review and rollback checks. |

Within a wave, complete the listed prerequisites before a dependent capability’s acceptance review. Parallelize independent work. A pilot may use curated or manually acquired evidence to exercise the interface while source coverage grows.

## Foundations and proposed technology

| Ref | Foundation | Existing starting point | Add or evaluate |
|---|---|---|---|
| **F1** | Policy Trackr application and legislative corpus | Streamlit, SQLite, cached bills and votes, topic rules and tags, tracked research, worker and job history. | Versioned adapters and an action read model. Preserve current paths, cache IDs, quota behavior and workspace scope. |
| **F2** | Municipal source and evidence intake | Municipal research, known Legistar and alternate portal paths, manual intake design. | Cron discovery, portal adapters, artifact versions, OCR and source coverage. Use local tabs and worker tasks before adding a separate service. |
| **F3** | Rosters, subjects and identities | Legislative people and staff maps, Sonoma Reader entities, official directories and CivicData’s desktop bridge. | Dated offices and aliases, typed crosswalks, reviewed identity links and role provenance. |
| **F4** | Finance and reproducible calculations | Reviewed Sonoma Reader SQLite projections, schedule controls and reconciliation workflow. | Versioned imports, immutable observation history, counted vs. excluded decisions, discrepancy reporting and Explain This Total. |
| **F5** | Research and operations | Policy Trackr saved views, Topic Inbox, tracking and durable jobs. | Cases, watches, priorities, user/manual recovery, review queues and source-backed alerts. |
| **F6** | Evidence, time and retrieval | Source IDs, source documents, local model concept and existing SQLite data. | Start with full-text and relational queries. Consider vector indexing, document diff, graph traversal or temporal projections only when evaluation makes the use case concrete. |
| **F7** | Geography, implementation and outside systems | Public boundary candidates and existing agency or project sources. | Add versioned geographic data, procurement and implementation records. Consider PostGIS for measured spatial workloads or GeoJSON for simpler distribution. |
| **F8** | Access and portability | Private Policy Trackr workspace and local authenticated CivicData workflow. | Approved public-reference imports, scoped project access, safe exports and documented restores. Keep voter-file records and matches within the authorized local setting for the initial companion pilot. *(Superseded for this deployment by owner decision D2, 2026-12-09: an admin-only private-server store; see GE-033.)* |

Use the existing VPS and its observed deployment path before changing infrastructure. Authoritative decisions, votes, evidence locators and finance totaling remain deterministic and reviewable. Model-based classification or discovery can suggest evidence and relationships, with an auditable review path and clear coverage limits.

## Implementation paths

Each entry links to its registry ID. Prerequisites list other capabilities, while foundations indicate the source or architecture work it relies on. The first and expanded slices are proposed deliverables. The verification line is the minimum evidence to review before promotion.


### GE-001

**Issue timelines across governments** · Wave A · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-001)

**Foundations.** F1, F2. **Prerequisites.** None.

**First slice.** Create a typed action projection from cached Policy Trackr bills and roll calls plus municipal evidence. Give source-native identities separate namespaces and map issue membership independently of action-to-action relationships. Add searchable filters for authority, type, status and date.

**Expanded slice.** Add saved cross-government issue views and watch events, then extend adapters to regional boards, agency rulemaking and other official records as coverage is validated.

**Verify.** One CEQA fixture includes federal, state and independently classified local actions. A standalone local action appears with zero cross-links. An explicit crossover resolves to the correct bill session and exact cited passage.

### GE-002

**A map of who can make the next decision** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-002)

**Foundations.** F1, F2. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001), [GE-006](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-006), [GE-008](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-008).

**First slice.** Record owning body, current procedural step and next official event from bill history or municipal records. Begin with a chronological responsibility panel and dated authority links.

**Expanded slice.** Build a graph view of referrals, assignments, overlapping jurisdictions and implementing agencies. Keep powers and roles attached to effective dates and reviewed sources.

**Verify.** A referred bill and a delegated local action show different next decision makers. An unknown or contested authority stays visible with a source gap.

### GE-003

**An agenda change that tells you what changed** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-003)

**Foundations.** F2. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001), [GE-031](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-031).

**First slice.** Compare two official document versions using stable item IDs and reviewed fallback matching. Normalize whitespace for comparison while keeping exact version hashes and page citations. Show added, removed and changed passages.

**Expanded slice.** Use structural PDF extraction, OCR regions and clause-aware diffs for revised staff recommendations, rescheduling and addenda. Send the material changes to watches.

**Verify.** A same-URL replacement retains both files and identifies a changed recommendation. A missing original is labeled and cannot produce an invented diff.

### GE-004

**A history of where the language came from** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-004)

**Foundations.** F2, F6. **Prerequisites.** [GE-003](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-003), [GE-023](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-023).

**First slice.** Extract comparable clauses from drafts and adopted texts, preserve document ordering and show literal similarities with both source spans.

**Expanded slice.** Use similarity retrieval and timeline analysis to suggest language lineage or reused model ordinances. Review documented attribution separately from textual similarity.

**Verify.** Two nearly identical clauses are discoverable. Only the example with an explicit source gets a verified lineage link.

### GE-005

**A policy comparison workbench** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-005)

**Foundations.** F1, F2, F6. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001), [GE-006](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-006).

**First slice.** Let staff select actions and map evidence to a comparable rubric, such as scope, exemptions, effective date and implementing body. Keep quoted source text next to each field.

**Expanded slice.** Save issue-specific comparison templates. Suggest candidate values and show coverage by jurisdiction. Extend to implementation comparison through GE-037.

**Verify.** Two city ordinances with different exemptions are correctly distinguished. A missing field displays unknown and has no invented default.

### GE-006

**Follow proposed, adopted and effective dates** · Wave A · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-006)

**Foundations.** F1, F2. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001).

**First slice.** Normalize observed events for proposal, referral, hearing, adoption, signing and effective date. Preserve source-native status, date precision and conflicting date observations. Use cached bill history and official local records.

**Expanded slice.** Add optional scheduled checks for pending steps. Record conditions on future effective dates and corrections without rewriting previously published history.

**Verify.** A scheduled hearing, completed vote and effective date render separately. A date contingent on another action is labeled as provisional.

### GE-007

**A map that changes with the record** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-007)

**Foundations.** F2, F7. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001), [GE-002](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-002), [GE-008](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-008).

**First slice.** Use dated public boundaries and stable jurisdiction IDs to attach comparable geography to actions and offices. Start with linked static maps and a chosen effective date.

**Expanded slice.** Evaluate PostGIS or versioned GeoJSON with a web map when geometry joins become routine. Preserve source, CRS and boundary vintage. Surface partial overlaps with uncertainty.

**Verify.** A redistricting fixture shows different maps before and after the effective date, and split geographies retain multiple documented overlaps.

### GE-008

**A term-aware elected-official profile** · Wave A · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-008)

**Foundations.** F1, F3. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001).

**First slice.** Create person, seat and dated officeholder terms. Crosswalk LegiScan and roster identifiers to verified local and state records. Present standalone actions and separately linked campaign views.

**Expanded slice.** Add transitions, historical office terms and source-backed staff and committee roles. Use a review queue for identity merges and reversals.

**Verify.** A person changing office and two people with the same name remain correctly attributed. Every pilot term has a source or an explicit verification gap.

### GE-009

**A sourced position history** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-009)

**Foundations.** F2, F3. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001), [GE-008](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-008), [GE-010](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-010).

**First slice.** Build a timeline of distinct votes, motions, statements and written positions. Cite the exact quote or row and retain capacity, date and target.

**Expanded slice.** Group related episodes, compare wording and motions, and let reviewers identify contradictions or changed positions with citations.

**Verify.** A procedural vote and a final vote are distinct. A quotation never becomes a vote or an inferred policy position.

### GE-010

**Meeting minutes you can navigate by action** · Wave A · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-010)

**Foundations.** F2. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001), [GE-031](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-031).

**First slice.** Use official meeting items, minutes and action history to link motions, results and recorded votes. Treat approvals and agenda appearances as different events. Show draft or missing minutes explicitly.

**Expanded slice.** Align authorized captions or transcripts to action timecodes. Represent consent groups once with links to their covered items. Add named vote automation per body only after source-level verification.

**Verify.** A finalized item opens its exact vote source. A pass with no names keeps member votes unknown. Consent grouping does not inflate vote counts.

### GE-011

**Public participation history** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-011)

**Foundations.** F2, F3, F5. **Prerequisites.** [GE-008](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-008), [GE-010](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-010), [GE-031](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-031).

**First slice.** Add testimony, comment and coalition letter record types. Capture speaker or signer as published, represented organization when evidenced, meeting item and page or timecode.

**Expanded slice.** Index transcript passages and public comment packets. Add review for speaker names, organization attribution and clusters of related submissions.

**Verify.** Two same-name speakers are not merged. A submitted letter is visible even with no named person or vote link.

### GE-012

**Institutional profiles** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-012)

**Foundations.** F3, F4. **Prerequisites.** [GE-008](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-008), [GE-011](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-011), [GE-014](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-014).

**First slice.** Represent organization, committee and agency entities with dated typed roles. Pull supported public links from the roster, Reader and municipal evidence.

**Expanded slice.** Add contracts, memberships, coalitions and related bodies. Provide an evidence-backed organization timeline and review of aliases or reorganizations.

**Verify.** An organization can appear as commenter, filer and contractor without collapsing roles or double-counting an event.

### GE-013

**An appointment and delegation tracker** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-013)

**Foundations.** F2, F3. **Prerequisites.** [GE-008](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-008), [GE-010](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-010).

**First slice.** Extract explicit appointments, renewals and delegations from resolutions and minutes. Capture delegating body, appointee, remit, start, end and evidence where available.

**Expanded slice.** Watch vacancies, expiration, successor appointments and changed mandates. Match dated role changes to GE-008 after review.

**Verify.** An appointment that starts later is labeled incoming. A missing term date is visible and does not generate a guessed deadline.

### GE-014

**A campaign finance explorer** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-014)

**Foundations.** F4. **Prerequisites.** [GE-008](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-008).

**First slice.** Reuse a read-only Sonoma Reader projection and reviewed accounting treatments. Add finance search, filing versions and Explain This Total before showing verified totals.

**Expanded slice.** Add validated County/state connectors, paper intake and typed links to committees, races, offices and issues. Preserve filed and known coverage periods separately.

**Verify.** Reproduce the SMART Measure B control to the cent. A duplicate or overlapping notice adds no extra dollars. An OCR dispute and missing filing stay visible.

### GE-015

**A funding path you can audit** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-015)

**Foundations.** F4. **Prerequisites.** [GE-012](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-012), [GE-014](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-014).

**First slice.** Build a trace from reviewed funding observations, starting with explicitly identified transfers or reported support and opposition. Show authority, measure, date and source for each step.

**Expanded slice.** Explore bounded graph traversal for reviewed edges. Retain single observations, overlaps and gaps, with a view that distinguishes evidenced paths from proposed matches.

**Verify.** Trace one documented transfer to its filing and a reported expenditure to its source. A speculative route cannot appear as verified or change totals.

### GE-016

**A finance comparison with equal reporting windows** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-016)

**Foundations.** F4. **Prerequisites.** [GE-014](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-014).

**First slice.** Add common comparison windows and independently selected accounting measures above reviewed finance views. Flag partial coverage, cumulative values and unitemized components.

**Expanded slice.** Create scoped profiles for cohorts of committees, election periods and amendments. Allow reference windows and reproducible export snapshots.

**Verify.** Two comparable period amounts reconcile. A cumulative figure or partially covered window is labeled and excluded from any incompatible sum.

### GE-017

**Finance changes worth looking at** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-017)

**Foundations.** F4, F5. **Prerequisites.** [GE-014](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-014), [GE-028](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-028).

**First slice.** Emit a reviewed finance change feed when amendments, resolved overlaps, new periods or changed counts produce a difference. Link to before/after Explain This Total.

**Expanded slice.** Score review priority using scope, affected exports or user watches. Group repeated alerts without hiding distinct corrections.

**Verify.** Replaying an import emits no new alert. A real amendment yields one explainable change with both calculation versions.

### GE-018

**An authorization-to-payment trail** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-018)

**Foundations.** F2, F4, F7. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001), [GE-010](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-010).

**First slice.** Model separate evidenced stages for authorization, budget, solicitation, award, amendment and payment. Begin with a curated project case and manual authoritative documents.

**Expanded slice.** Add public procurement and disbursement connectors where available. Link verified contract IDs and maintain distinct stage amounts and fiscal periods.

**Verify.** A contract ceiling and an actual payment display separately. An unrelated vendor spelling does not connect two records.

### GE-019

**A decision-to-delivery tracker** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-019)

**Foundations.** F2, F5, F7. **Prerequisites.** [GE-002](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-002), [GE-006](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-006), [GE-018](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-018).

**First slice.** Create a private commitment timeline with decision, responsible authority, target date, source and implementation state. Start with one resolution and one later progress report.

**Expanded slice.** Pull approved appropriations, contract changes and implementation evidence into the same chronology, with editable issue-specific milestone templates.

**Verify.** Staff can trace one approved commitment through implementation evidence. A forecast or overdue item remains distinct from a verified result.

### GE-020

**Outcome follow-up after the public attention fades** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-020)

**Foundations.** F5, F7. **Prerequisites.** [GE-019](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-019), [GE-029](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-029), [GE-030](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-030).

**First slice.** Make post-decision follow-ups part of commitments and cases, with an owner, due date and expected source. Put them in existing review views.

**Expanded slice.** Suggest follow-up checks when an ordinance sunsets, a grant report is due or a board changes. Queue bounded acquisition and reopen the case when evidence arrives.

**Verify.** A scheduled follow-up survives reload and temporarily inaccessible sources, and a found record updates the case with a citation.

### GE-021

**A persistent investigation** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-021)

**Foundations.** F5. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001), [GE-030](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-030).

**First slice.** Add a persistent case over a saved question with scope, sources, owner, hypotheses, findings, unresolved leads and next check. Use the existing worker for bounded jobs.

**Expanded slice.** Support timed follow-up, case dependencies and structured handoffs. Preserve investigation history and let staff rerun a scoped search when the corpus changes.

**Verify.** A second researcher can see checked sources, pick up a missing record and continue the case without the original owner.

### GE-022

**A record of unanswered requests** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-022)

**Foundations.** F5. **Prerequisites.** [GE-021](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-021), [GE-030](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-030), [GE-031](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-031).

**First slice.** Create an acquisition task tied to a coverage gap, with targeted source, body, period, owner and follow-up history. Allow request drafts and manual logging of correspondence.

**Expanded slice.** Match authorized incoming attachments or responses to open requests. Add one-click resolution review and notify cases that rely on the missing evidence.

**Verify.** A response can fill a gap without replacing the original request or losing evidence of a partial reply.

### GE-023

**Search by meaning and exact evidence** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-023)

**Foundations.** F1, F5, F6. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001), [GE-031](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-031).

**First slice.** Start with existing filters and SQLite full-text search over permission-filtered metadata and evidence passages. Expose literal hits and query scope.

**Expanded slice.** Evaluate vector or semantic retrieval for longer documents, combined with exact identifiers, dates and authority filters. Scope model access before retrieval and record ranking reasons.

**Verify.** Exact filing IDs resolve correctly. A paraphrase can retrieve a relevant passage in an evaluation set, without surfacing inaccessible records or suggesting an unsupported match as fact.

### GE-024

**Evidence packs for a colleague or a meeting** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-024)

**Foundations.** F5, F6. **Prerequisites.** [GE-021](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-021), [GE-023](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-023).

**First slice.** Export a selected case or issue view with IDs, date, evidence links, coverage and reviewer notes. Attach approved artifacts where rights and scope permit.

**Expanded slice.** Produce reusable PDF, Markdown and machine-readable evidence packs. Add portable manifests verifying file hashes and source version correspondence.

**Verify.** A colleague can open an offline pack, trace findings to approved evidence, and tell which attachments or records are missing.

### GE-025

**Correction-aware briefings** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-025)

**Foundations.** F4, F5, F6. **Prerequisites.** [GE-003](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-003), [GE-017](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-017), [GE-021](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-021), [GE-024](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-024).

**First slice.** Track which source versions and calculation IDs support findings and briefings. When records change, mark affected claims for review and preserve earlier versions.

**Expanded slice.** Build change impact previews across reports, charts, issue notes and exports. Offer superseding briefs with compared text and reviewer approval history.

**Verify.** Amended minutes flag only dependent claims. The old briefing remains reproducible and a reviewed replacement links back to it.

### GE-026

**Institutional memory** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-026)

**Foundations.** F3, F5. **Prerequisites.** [GE-021](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-021), [GE-024](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-024).

**First slice.** Persist decisions, rejected leads, dated notes, role history and review rationale in cases and issue workspaces. Index by subject, date and access scope.

**Expanded slice.** Add evidence-backed cross-case links, team handoffs and archive restore. Help staff rediscover findings when a nearby issue reappears.

**Verify.** An old case remains usable after reassignment. A prior conclusion opens its original evidence and explains why a lead was dismissed.

### GE-027

**Watch almost anything** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-027)

**Foundations.** F1, F5. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001), [GE-023](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-023), [GE-030](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-030).

**First slice.** Extend current tracked items and Topic Inbox patterns into watches for issues, cases, people, committees and scoped searches. Store watch definitions and reviewed changes.

**Expanded slice.** Add per-user cadence, priorities, subscriptions and rules, plus change grouping across duplicated sources. Separate deadline alerts from routine digests.

**Verify.** One meaningful new action produces one alert per configured watch. Replays and unaccepted classification changes produce no duplicate notifications.

### GE-028

**A deadline inbox** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-028)

**Foundations.** F2, F5. **Prerequisites.** [GE-006](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-006), [GE-027](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-027), [GE-030](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-030).

**First slice.** Combine published hearing and participation dates, configured filing deadlines and assigned research tasks in a personal or team inbox. Tag authority and certainty.

**Expanded slice.** Add calendar export and change notices for corrected dates. Watch dependent milestones in scenarios through GE-036, with a separate forecast state.

**Verify.** A changed official date updates the inbox, cites both versions and does not produce an invented deadline for a record with no date.

### GE-029

**One briefing, different jobs** · Wave B · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-029)

**Foundations.** F2, F5. **Prerequisites.** [GE-003](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-003), [GE-027](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-027).

**First slice.** Start with a recurring issue brief using watch changes, sourced meetings and owner follow-ups. Let staff select and review the draft.

**Expanded slice.** Create role-specific views with saved filters and configurable alert cadence. Add verified transcript and finance changes as those feeds mature.

**Verify.** Two brief templates surface the intended subset from the same evidence. A sparse source period is described with coverage context.

### GE-030

**A visible work queue** · Wave A · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-030)

**Foundations.** F2, F5. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001).

**First slice.** Extend the existing durable worker for municipal acquisition, OCR, classification, finance intake and research. Expose scope, state, retry and the affected record. Use cron for approved source polling.

**Expanded slice.** Add duplicate request coalescing, deadline priority, pause/resume and workload isolation only after measuring actual needs. Keep quota budgets and health metrics visible.

**Verify.** A task survives a worker restart and retries safely. A failed parse is visible on the record and can be resolved through the intake UI.

### GE-031

**An intake desk with room for surprises** · Wave A · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-031)

**Foundations.** F2, F5. **Prerequisites.** [GE-001](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-001), [GE-030](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-030).

**First slice.** One intake workflow for approved source links, documents, pasted text and tabular records. Retain original bytes and locators, suggest mappings, and show partial or failed stages.

**Expanded slice.** Add OCR quality checks, editable column presets, page-range splitting and reprocessing with versioned extractors. Support unfamiliar artifacts as searchable evidence even if a domain parser cannot normalize them.

**Verify.** A bundle, scanned minute, unfamiliar spreadsheet and unsupported file each produce visible statuses. An authoritative correction preserves source history and overrides automatic tags where reviewed.

### GE-032

**Parallel research without duplicate work** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-032)

**Foundations.** F5. **Prerequisites.** [GE-021](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-021), [GE-022](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-022).

**First slice.** Expose case owner, reviewer, open tasks and active work. Let a team split a case and reconcile conflicting notes before approving findings.

**Expanded slice.** Support scoped notifications, cross-case duplicate suggestions and structured peer review. Apply access before searching cases or displaying assignment metadata.

**Verify.** Two researchers can work in parallel without overwriting each other, and both contributions survive the reviewed merge.

### GE-033

**A local CivicData companion** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-033)

**Foundations.** F3, F8. **Prerequisites.** [GE-008](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-008), [GE-012](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-012), [GE-024](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-024).

> **Owner decision, 2026-12-09 (D2):** CivicData will run on the private server in its own `civicdata.db`, reachable only by admin-tier users, instead of a local-only companion. The ID and wave are unchanged until the registry owner rescopes this entry. The protective intent becomes the acceptance check: zero voter fields in shared tables, logs, job payloads or model inputs, and no access below admin. See the [decision record](../discovery/2026-12-09/07_Owner_Decisions_and_Design_Updates.md#d2--online-private-deployment-and-access-tiers) and the [pre-installation checklist](../discovery/2026-12-09/08_Preinstall_Verification_Checklist.md#g-access-control-preconditions-07-d2-d5).

**First slice.** Add an approved public-reference bundle to the existing authenticated CivicData workflow, and show evidence alongside authorized local records. Keep local identity candidates, notes and corrections in scope.

**Expanded slice.** Evaluate improvements to the private integration only after data-use and access decisions. Test matches with synthetic records and persistent review history before real data is enabled.

**Verify.** Ambiguous matches require review, corrections are reversible, and the agreed local-only pilot sends zero voter-file fields or match results to the shared app.

### GE-034

**A rewind button for the whole record** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-034)

**Foundations.** F4, F6. **Prerequisites.** [GE-003](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-003), [GE-017](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-017), [GE-025](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-025).

**First slice.** Store publication and observation times for source versions and reviewed findings. Rebuild prior timeline or finance views from known versions and calculation IDs.

**Expanded slice.** Evaluate temporal projections or snapshots for larger read workloads. Display as-of dates and gaps where historical versions were unavailable. Preserve access checks when opening historical states.

**Verify.** An as-of view excludes subsequently received evidence while a later view shows the change, and both totals or findings remain reproducible.

### GE-035

**A regional early-warning system** · Wave D · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-035)

**Foundations.** F6, F7. **Prerequisites.** [GE-004](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-004), [GE-023](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-023), [GE-027](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-027).

**First slice.** Watch for recently posted passages and distinct jurisdictions with similar policy language. Begin with user-defined terms and side-by-side evidence.

**Expanded slice.** Evaluate similarity and change-point methods on reviewed examples. Add controls for templated boilerplate and issuance bursts. Flag possible connections for review.

**Verify.** An intentional test tracks language reuse while shared template boilerplate does not trigger the same priority. Verified coordination requires independent cited evidence.

### GE-036

**An agenda rehearsing workspace** · Wave D · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-036)

**Foundations.** F5, F7. **Prerequisites.** [GE-002](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-002), [GE-006](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-006), [GE-028](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-028).

**First slice.** Let a user branch a saved scenario from the current timeline, supply assumptions and add candidate dependencies or dates. Keep scenarios visibly distinct from official records.

**Expanded slice.** Use explicit dependency rules to recompute consequences such as changed monitoring deadlines. Permit comparative scenarios and check their resolved outcomes with later evidence.

**Verify.** A hypothetical continuance alters only the scenario workspace. The official meeting time, feeds and publication history stay intact.

### GE-037

**A commitment comparison across places** · Wave D · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-037)

**Foundations.** F6, F7. **Prerequisites.** [GE-005](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-005), [GE-018](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-018), [GE-019](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-019), [GE-020](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-020).

**First slice.** Build curated comparisons of documented implementation milestones, budgets and outcomes with source scope. Require comparable definitions before charting.

**Expanded slice.** Add configurable metrics and trends, with incomplete series and reporting differences shown. Evaluate richer temporal analysis after coverage improves.

**Verify.** Two compatible metrics can be compared. Different denominators or periods are labeled and kept out of a common ranking.

### GE-038

**Issue histories that update over years** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-038)

**Foundations.** F3, F6. **Prerequisites.** [GE-004](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-004), [GE-012](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-012), [GE-026](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-026), [GE-034](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-034).

**First slice.** Store historical aliases for programs and institutions with source and effective dates. Attach issue continuity links and allow reviewers to correct merges.

**Expanded slice.** Add similarity proposals for renamed programs, office reorganizations and recurring clauses, with rollover and history explicitly recorded.

**Verify.** A renamed program remains searchable under old and new terms, while a similarly named but separate program stays distinct.

### GE-039

**Research assistance across a long record** · Wave D · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-039)

**Foundations.** F5, F6. **Prerequisites.** [GE-021](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-021), [GE-023](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-023), [GE-025](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-025), [GE-030](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-030).

**First slice.** Create a retrieval-assisted research brief over a bounded, authorized evidence selection. Validate citations and save gaps or suggested follow-ups with the research case.

**Expanded slice.** Route scoped research jobs through approved worker tools. Add larger corpora or improved models only after measuring citation validity, reviewer burden, latency and cost.

**Verify.** Every cited passage in a pilot resolves to an authorized source and version. Conflicts and absent answers are surfaced and no consequential claim is auto-approved.

### GE-040

**A custom dashboard builder** · Wave C · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-040)

**Foundations.** F5, F7. **Prerequisites.** [GE-027](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-027), [GE-028](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-028), [GE-029](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-029), [GE-032](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-032).

**First slice.** Start with configurable saved views and pinned widgets using existing dashboard and filter patterns. Store template versions, ownership and authorized scope.

**Expanded slice.** Build a layout editor for issue cards, maps, deadlines and briefing templates with shareable configuration and portable exports.

**Verify.** Two workspaces can show different issue collections and deadlines. Sharing a template cannot confer access to underlying private records.

### GE-041

**A portable organizational history** · Wave D · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-041)

**Foundations.** F6, F8. **Prerequisites.** [GE-024](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-024), [GE-026](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-026), [GE-034](Grass_Engine_Wishlist_Implementation_Roadmap.md#ge-034).

**First slice.** Define an export bundle for approved evidence and metadata with stable IDs, artifact hashes, policies and version manifest. Keep local restricted inputs outside an unapproved bundle.

**Expanded slice.** Add restore and migration tools with integrity checks, format translators and redaction/rights checks. Document fidelity limits and support periodic rehearsals.

**Verify.** Restore an approved bundle into an isolated environment and re-open a historical finding, its source versions and coverage without reassigning IDs.

### GE-042

**In-app capability catalog** · Wave A · [Wishlist](Grass_Engine_Functions_Wishlist_Indexed.md#ge-042)

**Foundations.** F5, F8. **Prerequisites.** None.

**First slice.** Parse the committed wishlist registry into a private searchable Streamlit Capability Catalog. Use stable IDs and exact roadmap links. Protect the current published catalog if an import fails.

**Expanded slice.** Link implemented IDs to actual Streamlit views, user-visible job controls and authorized documents. Show permissions, deployment and coverage separately from development status. Track implementation links and release evidence on each update.

**Verify.** A new proposal appears after a registry refresh. A shipped item exposes its verified app entry point only in allowed workspaces. A stale or invalid catalog fails visibly and retains the last valid revision.

## Living document contract

The **wishlist registry** is the canonical list of capability IDs, titles, lifecycle status and wave. The **roadmap entries** own dependencies and acceptance checks. Implementation evidence attaches to the ID. This avoids keeping separate inventories by hand. The app catalog is a read-only projection of the published registry with links to verified implementation details.

### Lifecycle and ownership

| Status | Required evidence or meaning |
|---|---|
| Proposed | Description, stable ID and a starting implementation path. |
| Scoped | Intended user, proposed deliverable, prerequisites and acceptance checks are reviewed as part of an active build plan. |
| In progress | An owner and a linked task or change exist, with current blockers recorded. |
| Pilot | Tested in a limited environment, with actual evidence and known coverage limitations linked. |
| Live | A verified app location and applicable environment or release are recorded, with recent acceptance evidence and a recovery path. |
| Deferred | Record why, what evidence or decision would reopen it, and any replacement capability. |
| Retired | Preserve the ID, wording, last known implementation and replacement IDs. Keep incoming links resolvable. |

Lifecycle status is separate from current availability and data coverage. A live vote feature may cover one local body and still be unavailable for another. A feature can be live in one deployment and off in another. Show those limits in the app and preserve their effective dates.

### Update workflow

1. **Propose.** Allocate the next unused GE ID. Update the registry and add an implementation entry with a practical first slice and a measurable check. Reuse an existing ID for a refinement. For a split or merge, keep a link to successor IDs explicitly.
2. **Implement.** Reference the ID in the issue and pull request. Record the actual repository, modules, functions, migrations, worker job types, data scope and test evidence. Note any difference between what was planned and what shipped.
3. **Verify and publish the catalog revision.** Validate IDs and links, then record the action or test evidence for promotion. Associate each enabled feature with its authorized in-app destination, deployment version and eligible scope. Promote status only after verification. A renamed view keeps the same capability ID and updates its route reference.
4. **Maintain.** When a capability changes scope, prerequisites, coverage or entry points, update impacted entries and dependencies in the same change. Keep the previous published registry revision, write a short change reason, and let the app show unresolved blockers or corrections.
5. **Review periodically.** Assign a catalog owner for stale status, unverified route references and missing evidence. Generate a report of live entries with broken links, missing verification, or rollout scope drift. Keep rejected experiments linked to the reason and what could change the decision.

### In-app indexing contract for GE-042

A practical first implementation reads the committed Markdown registry tables with a Markdown parser. Resolve each row against a roadmap heading and the corresponding wishlist description. Use a small versioned index table or generated JSON projection to serve the Streamlit **Capability Catalog**. Preserve the last validated index on a failed refresh and show the error and commit reference in the admin view. An optional versioned metadata manifest can supply environment-specific enables and route identifiers once deployment-specific details are needed. The canonical capability meaning and lifecycle remain in the documents.

| Indexed field | Source and behavior |
|---|---|
| Capability ID, title, category, status, wave | Wishlist registry, with its Git commit or artifact revision. |
| Description, roadmap link and prerequisite IDs | Join by normalized GE ID. Index full text and exact IDs for app search. Preserve reverse dependency links. |
| Owner, implementation link, verification and last checked date | Reviewed PR, release or task metadata attached to the GE ID. Store source references and scope. |
| App destination and availability | Resolve an explicit view key, route or job entry. Apply workspace access before showing the destination or status of restricted capabilities. |
| Coverage, limitations and successor IDs | Store as dated metadata. Keep capability rollout distinct from source coverage and expose open gaps explicitly. |

Render **Search by capability ID, keyword, status, wave or topic** and show related prerequisites from each catalog card. An authorized user can open the relevant view, for example the Issue Register or Finance Explorer, or follow a planned capability to its roadmap entry. If a pilot is enabled in one body or environment, report that scope. Link relevant capabilities from views and jobs as they ship so discovery works in both directions.

Validate one registry row and one roadmap entry per ID, valid lifecycle values, existing and acyclic prerequisite IDs, all internal links, and required verification/entry-point metadata before a Live promotion. In a pilot, verify that an index refresh can add and retire records without duplicating IDs and that an invalid change retains the prior usable index. This catalog indexes capability descriptions and implementation metadata. It does not ingest operational records or private voter data.
