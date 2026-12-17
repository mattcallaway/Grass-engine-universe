# Grass Engine Universe

> This document records the earlier Policy Trackr-hosted design. The [standalone implementation stages](STANDALONE_IMPLEMENTATION_STAGES.md) govern app ownership, intake, publication, and job storage. Use this document for source adapters and design reference.
## LegiScan-first ingestion, classification and cross-referencing

**Design decision.** Build inside Policy Trackr’s LegiScan repository. Extend its SQLite corpus and Streamlit presentation. Keep the existing bill, session, person and roll-call records as the legislative backbone. Municipal records, Sonoma Reader exports and later sources enter through adapters that preserve their own identifiers and evidence. Federal, state, regional and local actions are first-class records. Each eligible action can be stored, indexed, classified, followed and cited on its own. The software base establishes how the app works. It gives no level of government priority in the register and requires no cross-jurisdictional link for inclusion. This is a proposed architecture for implementation review.

### What the inspected repository gives us

The current public LegiScan main checked for this plan is [`fcd557a`](https://github.com/mattcallaway/legiscan_private/commit/fcd557aac69150ccd270e3fc463118d688945028). Start with the [techmap, module atlas and function inventory](https://github.com/mattcallaway/legiscan_private/tree/fcd557aac69150ccd270e3fc463118d688945028/docs/techmap), the [audit current-status summary](https://github.com/mattcallaway/legiscan_private/blob/fcd557aac69150ccd270e3fc463118d688945028/docs/techmap/CURRENT_STATUS.md), and the audited application baseline at `95d5f75`. The latest repo already provides Topic Inbox rules and auto-tagging, Civic Tags suggestions with phrase/source-field evidence, Daily Review, a durable worker queue with claims and heartbeats, scheduled refresh and shared LegiScan quota controls. Preserve those working behaviors and verify the deployed revision separately.

Use the municipal adapter to normalize agenda items, decisions and their extracted text for the existing classifier and civic index. Extend classification targets beyond bill IDs, keep private Topic Inbox rules distinct from shared Civic Tags, and preserve the current bill behavior. Add municipal job types and extend queue controls only where needed for priorities, scoped reclassification, duplicate requests and safe recovery. Review the audit’s affected paths and applicable deployment findings before using them for the pilot, especially saved views, competing refresh requests, and coordinated web/worker deployment.

## 1. Ingestion runs in the application’s worker

```mermaid
flowchart TD
  T["VPS scheduler"] --> J["Durable job queue"]
  U["Streamlit request or upload"] --> J
  J --> D["Discover and acquire"]
  D --> V["Version and extract"]
  V --> C["Classify and suggest links"]
  V --> F["Publish searchable evidence"]
  C --> R["Validate or review"]
  R --> F
  F --> W["Saved views and watches"]
```

The web app and the worker share records and job history. A VPS cron entry invokes a municipal discovery command that scans configured official calendar pages and enqueues acquisition work in the existing durable worker. Use a supervised worker for downloads and processing. Keep the municipal trigger separate from the legislative refresh timer and quota budget. A user click creates the same job request as the schedule. The worker uses its own database connection and completes work independently of the Streamlit session. The app displays progress, records a terminal outcome, and can notify a watch on a material change.

### Source registry and polling

Register each source with its jurisdiction and body, authoritative landing URL, adapter, allowed fetch endpoints, time zone, expected document classes, cadence, backfill range, last success per stage and source owner. Maintain cursors for incremental discovery and revisit windows for recent meetings whose records are still changing.

| Source family | First acquisition path | Follow-up behavior |
|---|---|---|
| County and Santa Rosa calendar pages | The baseline is scheduled scanning of official calendar pages and linked meeting-detail pages. Discover agenda, packet, minutes and attachment links from publicly posted pages. The first build assumes no municipal API. | Poll upcoming and recent meetings, revisit items with pending minutes, and test pagination, portal amendments, cancellations and same-URL file replacements. Preserve manual intake when a page or document is inaccessible. |
| Other meeting portals | Adapter for the specific official portal, feed or index. A manual path stays available for archives and clerk-provided documents. | Confirm document coverage per body. A 200 response with an unexpectedly empty listing is a reviewable failure. Compare against prior results and the authoritative portal. |
| Manual public records | Upload PDFs, links, transcripts, CSVs or records obtained from a clerk. Capture source and body, date, expected role, and acquisition context. | Process through the same queue. Offer duplicates and likely meetings for review. Add missing source metadata before treating a finding as verified. |
| Cached legislation | Read existing corpus tables or a consistent export with the existing IDs. | New dashboard jobs use zero LegiScan requests. Cache gaps are recorded separately. Keep refresh and approved backfill with one quota-accountable legislative process. |
| Sonoma Reader and later datasets | Import reviewed, versioned exports with an adapter and field mappings. | Reconcile amendments, accounting treatment and coverage to source. Treat a new type, such as an endorsement archive or procurement dataset, as a new source contract. |

Use conditional requests when supported, plus a content hash on acquired bytes. A meaningful distinction is required between a publisher’s original timestamp, the retrieval timestamp and a meeting or decision date. Use the body’s local date for display and retain a precise time zone when available. Set routine cadence from observed publication patterns. A suggested starting profile is several checks daily for upcoming meetings, daily follow-up on recent meetings with incomplete records, and a lower-priority scheduled historical crawl. Rate limits, backoff and per-run acquisition caps are source-specific.

### From meeting listing to evidence

1. **Discover records.** An adapter returns provider keys, body, meeting time or date, status, artifact links and observed publication details. Retain source listing snapshots or relevant parsed observations so disappearance and changed metadata can be explained.
2. **Acquire documents.** Download or register a manual file. Confirm media type, size and scope. Store bytes in a private, content-addressed VPS archive, with a reference and hash in SQLite. A repeated hash can reuse stored bytes. An identical file attached to two items can retain two distinct source relationships.
3. **Version and extract.** A URL that changes bytes creates a new document version. Extract structured provider data and PDF text first, then OCR where needed. Store page/item locators, spans, language, extractor version and quality status. Preserve distinct roles for agenda, packet, addendum, staff report, draft minutes, approved minutes, resolution and transcript. A translation or attached copy gets a relationship with the original.
4. **Normalize municipal events.** Match agenda items to actions in minutes using provider item IDs where available, then reviewed candidate matching within the same body and meeting. Store motions, changes, outcomes, and named votes separately. Retain scheduled, continued, withdrawn and cancelled items. An approval outcome alone leaves individual votes unknown unless the source attests to specific members.
5. **Index and annotate.** Searchable evidence is available once extraction is validated. Deterministic mappings and model jobs propose additional classifications, links and summaries as separate records. Show when enrichment is pending.
6. **Publish and notify.** Use short transactions to publish accepted database projections. Mark a job checkpoint only after committed inputs or outputs are recoverable. Use a change record to drive watches, and deduplicate the same change across retries. Preserve original citations when a newer version appears and flag affected findings for review.

An adapter failure must leave previously captured evidence accessible. Track states such as expected, discovered, downloaded, extracted, under review, superseded, missing, stalled and unavailable. Pending minutes are distinct from unavailable extraction or a genuinely missing document.

## 2. Users can request and prioritize work

Give the existing sidebar a **Research Queue** and put quick actions on meeting, issue, bill and source pages. The relevant record supplies scope before the user types anything. An optional text box converts a natural-language instruction to a visible, editable job request. The application validates the result against available operations and permissions. The model suggests a request. It never executes an arbitrary URL, command or database mutation.

| User wants | Request shown before submission |
|---|---|
| “Check Santa Rosa for next week’s revised packets.” | Discover and fetch revisions. Santa Rosa City Council. Date range. Run now. Use registered official sources. |
| “Give the Healdsburg ordinance priority before Thursday.” | Prioritize this issue’s pending acquisition and extraction jobs. Show deadline, affected jobs and dependencies. Include documents already available for classification. |
| “Classify these 12 minutes for housing.” | Classify selected document versions or individual items. Use the current housing taxonomy and proposed links. Show the selection and preserve review decisions. |
| “Reclassify all fall agendas using the revised climate categories.” | Preview affected dates, source bodies, current labels and expected workload. Run a bounded proposal batch against the new taxonomy version. |
| “Look for the minutes and tell me if there’s a recorded vote.” | Check official source for minutes, process the item if found, and extract a source-backed decision and named votes where available. A missing document creates a follow-up task. |

Each request records action, requester, owner or workspace, source selection, record or version scope, date span, deadline, priority, resource allowance, configuration version and follow-up mode. Support one-off requests and persistent watches that can ask the scheduler to run bounded checks on later changes. Offer **run now**, **raise/lower priority**, **pause**, **cancel remaining work**, and **retry** from queue views. Show dependency status, next scheduled attempt, progress, and reason for a pause. Large backfills or model evaluations have an estimate and preview so a user can narrow the scope.

Use four practical priority classes: deadline, interactive, routine, and backfill. Apply source politeness and workload budgets across all classes. Promote aged work so routine tasks continue. Give upstream blockers the urgency of their dependent jobs. Deduplicate concurrent work by action, target, version and processing configuration. A second request joins the existing work and can raise its effective priority without creating another download. A running task can pause between units, preserving completed stages. Keep separate acquisition, OCR and inference capacity so a reclassification batch cannot stall new meeting downloads.

Use worker leases and heartbeats for interrupted work, bounded retries for transient failures, and operator review for repeated failures. Avoid holding a SQLite write transaction during downloads, OCR or inference. Start with short, serialized or bounded writes compatible with the existing corpus, and measure contention before changing database infrastructure. Preserve existing bill search and refresh behavior throughout rollout.

## 3. Classification belongs to an item, passage or record

Separate **source metadata**, **issue taxonomy** and **proposed relationships**. An approved minutes PDF is a document role. “Housing affordability” is a topic. “This motion cites AB 123” is an evidence-backed relationship. The user should be able to accept one while editing or rejecting another.

| Mode | Behavior |
|---|---|
| **Automatic on arrival** | Use official metadata and deterministic mappings for body, dates, artifact role and reliable identifiers. Feed agenda items, passages, motions or statements into adapted Topic Inbox rules and Civic Tags. A local model can propose additional labels after the rules-based paths are verified. Return controlled label IDs, cited spans, an explanation of match type, and abstentions. A packet can show the union of its items’ approved topics. |
| **Manual classification** | Let authorized editors add or remove labels, assign an item to an issue, set a reason and evidence, or lock a choice. Show source metadata alongside the editable labels. Keep personal watch tags separate from workspace-wide classifications. |
| **Automatic on taxonomy or extraction change** | Select changed documents, affected labels and stale source versions. Reuse stored spans when their inputs are unchanged. Re-extract only where the version or extractor changed. Stage proposals with the configuration that produced them. |
| **User-requested reclassification** | Preview scope and proposed additions, removals and unchanged labels. Let the reviewer accept selected changes or promote tested low-risk categories in bulk. Preserve manual locks. Only a deliberate human edit changes a lock. Retain prior results, who approved the replacement, and a rollback path. |

An automatic assignment records target ID, target version, taxonomy and label version, method, run ID, rule or model configuration, evidence span, confidence or abstention, effective state, and review decision. Keep automatic suggestions from replacing accepted results by default. Apply a precedence policy per workspace and target. A manual rejection suppresses repeated equivalent suggestions until the source changes or a reviewer deliberately reopens it. A new document version can trigger a fresh review and surface the old decision with its original evidence.

Give topics durable IDs. A rename preserves the ID. A merger or split gets a recorded mapping and a review batch. An issue watch keeps its own definition, aliases, exclusions and revision history so alerts do not silently drift. Rebuild derived views for accepted changes. Deduplicate alerts and suppress notifications for scoring-only changes that do not alter the accepted status.

Evaluate rules and the local model against a reviewed sample with positive cases, negatives, ambiguous passages, multi-topic items, revisions and scans. Measure precision and recall by label, abstention, citation validity and reviewer workload. Start by auto-publishing source metadata and straightforward deterministic matches. Promote topical labels only after validation. Statements about a person’s position, consequential identity matches and finance claims retain explicit source-backed review.

## 4. Integrate new data using typed joins and a common evidence layer

Keep the existing LegiScan IDs in their current tables. Give foreign sources their own provider namespace and external IDs. Do not manufacture bill IDs for city actions. Use explicit crosswalk rows to join source-native records to durable internal subjects. Treat an internal person identity separately from dated offices, roles and campaign affiliations.

| Proposed table family | Required links and role |
|---|---|
| `sources`, `source_records`, `retrievals` | Provider namespace and source-native key, scope, retrieval attempt, checkpoint, URL and observed status. |
| `documents`, `document_versions`, `evidence_spans` | Logical document, immutable content hash, source identity and locator. Include page, item, transcript time or row references with extraction metadata. |
| `bodies`, `meetings`, `agenda_items`, `motions`, `local_votes` | Meeting and body identity, status and timestamps, proposed versus recorded action, person/term references where verified, and source citations. |
| `public_actions`, `issue_memberships` | Shared register of independently eligible public actions and their separately reviewable issue associations. Each row retains governing level, jurisdiction, body, action type, source-native status, display status, event date, evidence and a link to its source-native record. An issue can include actions from any authority. |
| `subjects`, `source_identities`, `officeholder_terms` | Stable topic, person, body, organization or committee identity, mapped provider keys, role dates and reviewed merge decisions. Reuse existing `people_mapping` as a legacy legislative/staff mapping input. |
| `statements`, `filing_observations`, `public_positions` | Attribution, scope, event date, source and review state. Preserve as-filed values and the authority's revision history. |
| `taxonomy_versions`, `classification_runs`, `classifications`, `review_decisions` | Versioned taxonomy, classification provenance, review, effective acceptance and historical state. |
| `record_links`, `link_evidence` | Typed links with source and target IDs, evidence spans, observation dates, basis, review state, and conflict or supersession. Keep candidate links out of verified timelines and totals. |
| `watches`, `research_cases`, `job_requests`, `job_attempts` | User or workspace ownership, query/priority/scope, task dependencies, provenance and progress. Keep operational data separate from public evidence. |

**First-build requirement.** Ship the shared register with cached state and federal actions and local actions from cron scans or manual upload. A local action with no bill citation must appear under an issue on day one. Municipality-wide backfill, sophisticated crossovers, and optional model enrichment can follow once those paths work.

For every adapter, require a source contract that declares what it owns, how it identifies records, what can revise or supersede them, how to cite them, and what partial coverage looks like. Enforce uniqueness at the source-key and version levels. Use explicit foreign keys to concrete records or a validated shared subject/record registry for cross-type links. Preserve names as filed and alias mappings. An ambiguous match queues review, with rollback and downstream reindexing if an identity link is corrected.

Define predicates with allowed endpoints, such as `agenda_item_cites_bill`, `motion_addresses_issue`, `member_cast_vote`, `statement_by_official` and `filing_reports_payment`. Use exact authoritative identifiers and an explicit source reference first. Date, jurisdiction, similarity and the model can suggest candidates. An item that references “AB 123” needs the bill’s jurisdiction and session resolved. A repeated person name needs independent disambiguation. Keep jointly occurring names searchable as co-mentions without assigning a relationship.

Build combined search and timelines as read models over these typed records. In the existing Streamlit interface, add views for **Meetings & Decisions**, **Issues**, **Research Queue** and **Review Inbox**. Extend **Saved Views** to persist scope and filters across data types, and the **Legislator Directory** to surface verified local roles, cross-level statements and linked official actions. Keep the existing detailed bill presentation and expose original source links in an evidence drawer. Only public or otherwise authorized text enters the shared model workflow. Voter-file lookups remain in the local companion described in the expanded product plan.

## 5. One issue register across levels of government

A saved issue opens a searchable **action register**. Its unit is a substantive public action, such as an introduced bill, a recorded vote, a proposed ordinance, an adopted resolution, a rulemaking action or a board decision. Bills and ordinances can link to their own histories and supporting documents. A packet, duplicate attachment and revised PDF can all support an action without becoming extra actions. A proposal and its adoption can both appear as separately cited events. Attributable statements can be included as a distinct record type. Standalone records qualify by topic evidence and source scope. Crossovers add context when present.

| What the register shows | Design rule |
|---|---|
| Levels and authorities | Show Federal, State, Regional or Local with jurisdiction and body, such as U.S. Congress, California Legislature, a regional board, or a city council. Keep level and geography separately filterable. |
| Action and status | Preserve the source type and status, plus a common display status for filtering. A federal introduced bill, proposed state regulation, local hearing and adopted city ordinance keep their distinct labels. |
| Why an item appears | Show the topic label and the passage or rule that matched it. Include direct terminology, reviewed aliases and substantive topic matches. Keep uncertain matches inspectable as suggestions. |
| Search and order | Search issue membership, full text, action IDs, bodies and jurisdictions. Filter by level, geography, kind, status, date, watch and crossover status. Sort by relevance or date with no level-of-government boost. Support grouped views without removing the combined register. |
| Crossovers | Show a separate sourced link for an explicit citation, formal endorsement or opposition, response, implementation reference, or other documented relation. Display direction, relationship type and evidence. Use comparable subject matter as an issue connection. Require evidence for any claim of legal effect, authority, or causal connection. |

Topic association and action-to-action relationship are independent decisions. Two actions can share an issue without ever referring to one another. Records can share multiple topics. A documented crossover can be retained even when the related record is unavailable as a full import, using a sourced reference and an explicit coverage status. A model-suggested crossover remains in review until supported. When one is confirmed, show it on both records and generate a watch update where requested. A crossover is neither a duplicate nor a prerequisite for search, classification or notification.

### Example register for CEQA

These are illustrative records. They show how the register would display them.

| Level | Example | Why it appears | Crossover treatment |
|---|---|---|---|
| Federal | A congressional bill on federal environmental review with a provision addressing coordination with state review | Classified under the CEQA issue because an evidenced provision discusses the interface with California environmental review. Keep its federal bill status and separate federal-review tag. | Show any exact state citation from the text. Related federal review can also appear as a separately labeled comparison. |
| State | A California bill proposing changes to the CEQA review process | Bill text supports the CEQA topic. Show session, bill number, version and status. | Link a specific local resolution or other action only if a source supports that relationship. |
| Local | A city council vote approving a project and making a CEQA determination | The staff report and approved minutes support the CEQA topic and record the local decision. | The local action remains fully searchable, classified, followable and citable with no state or federal bill link. |
| Local | A county board resolution taking a position on a named CEQA bill | The resolution supplies the topic, board action and position. | Link the resolution to the correct bill and session, with the exact clause and direction of the relationship. |

In the same issue view, a researcher can filter to adopted local actions, then widen to see pending state and federal proposals. A CEQA watch can report a newly posted local determination immediately, even if there is no crossover. It can separately report that a county resolution now explicitly takes a position on a bill. A shared topic makes the comparison possible. The documents establish the relationship.

## Implementation checkpoints

| Checkpoint | How to verify |
|---|---|
| **Compatibility and cache** | Test migrations on a restorable copy of the current VPS database. Confirm existing bill search, saved views and roll calls retain their behavior. Verify zero LegiScan calls from dashboard reads, local document ingest and municipal classification. |
| **First import path** | Run manual upload plus scheduled County and Santa Rosa calendar-page scans without a municipal API. Replay one fixture twice, replace bytes at the same URL, and ingest approved minutes after the agenda. Confirm stable identity, preserved versions and source locators. |
| **Job operations** | Exercise recurrence, user priority, duplicate requests, worker restart, cancellation and a model outage. Confirm acquisition and search stay usable. Confirm a time-sensitive request progresses while a backfill is active. |
| **Classification** | Show automatic, manual and reclassification results for the same batch. Verify preserved locks and audit history, inactive stale suggestions, accepted-result diff, rollback, and idempotent watch updates. |
| **Issue register and cross-referencing** | Put federal, state and local fixtures on the same issue register. Confirm independent local actions appear in search, classification and watches with zero external action links. Confirm a real citation links to the correct bill session and the exact source passage. Use ambiguous names, reused bill numbers and thematic-only similarities as negative fixtures. Verify that candidate relationships remain reviewable and that topic membership alone makes no legal or causal claim. |
| **First operational trial** | Follow one real issue with independent local and state records, and a separately verified crossover where available. Measure acquisition coverage, revision detection latency, cited-result accuracy and reviewer workload over the pilot. |

**Implementation order.** Start with the shared action register and evidence schema, cached state and federal readers, and manual municipal intake. Add cron-driven calendar-page scanning and local classification through the existing worker and classification engine. Test a standalone local action on the same issue as cached legislation during the first build. Extend user priority, reclassification and watches through the same job and evidence model. Confirm the current LegiScan code and runtime before fixing exact table names or changing production.
