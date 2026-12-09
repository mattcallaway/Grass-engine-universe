# Integration, shared data and product design

## Architecture choices

| Approach | Advantage | Operational cost | Assessment |
|---|---|---|---|
| Shared portal and links | Quick start, easy to unwind | Navigation improves while search and evidence stay fragmented | Useful as a prototype |
| Federated apps with contracts | Preserves existing tooling and domain ownership | Each adapter needs versioning and freshness checks | Foundation for this project |
| Shared public intelligence database | Enables search, citations and report snapshots | Import, reference management and database operations | Use for reviewed projections and public-source ingestion |
| Full modular rewrite | Consistent UX and internal tooling | Highest migration and regression risk | Defer until evidence supports it |
| Hybrid of federation and shared evidence | Couples evidence and search without replacing working domain apps | Contracts and duplicate layer ownership must be explicit | Recommended |

The VPS platform owns source ingestion, stored public evidence projections, issue spaces and review history. Sonoma and Policy Trackr retain their current domain workflows. CivicData remains local. Priority Precinct Generator can later supply public-only geography and election components. Prefer relational joins and full-text search first. Add PostGIS once spatial joins are a regular need. A graph store is a later projection if a measured multi-hop workload cannot be served well by the relational model.

## Data model

| Record | Identity and required fields | Relationships |
|---|---|---|
| Source | owner, authority, protocol, canonical URL, scope, allowed uses, status | Has retrieval attempts and coverage intervals |
| Document and DocumentVersion | source-scoped external ID, immutable hash, retrieved and published dates, role, mime, bytes reference, visibility | Versions linked by supersedes, duplicate or translation |
| EvidenceSpan | version ID, physical page, printed label if present, item/row or time offset, excerpt | Supports or qualifies an observation |
| Observation | domain, producer and schema version, source row key, recorded and effective timestamps, evidence links | Projects into facts through a reviewed policy |
| Entity and Alias | type, platform ID, authority identifiers, as-filed label, validity window | Names and roles can be many-to-many with sources |
| Assertion | subject, predicate, object, jurisdiction, dates, confidence method, reviewer state | Many evidence spans with support, qualification or contradiction |
| Meeting and Item | public body, source-scoped event ID, date precision, original item key, lifecycle status | Has attachments, votes and official instruments |
| Bill and Action | jurisdiction/session, source bill key, document version, action date and body | Has texts, outcomes and related policy issues |
| Filing and TransactionObservation | authority/filer, period, revision and schedule, signed cents, count treatment | Links amended or duplicate reports and beneficiary roles |
| Contest and GeographyVintage | election date, authority ID, target office/measure, shape edition/effective dates | Versioned crosswalk, certified vote observation and relation to districts |
| Coverage and AcquisitionTask | jurisdiction/body, record class, period, last verified, scope/state, reviewer | Links retrieval, evidence and outstanding request |
| Issue and ReviewDecision | workspace, issue ID, pinned records, rationale, reviewer, review timestamp | Carries chronology, saved queries and decisions |
| Job and ModelRun | versioned operation, dedupe key, input hash, runtime/model identity, stage, timings | Produces derived records and traceable decisions |

Entity resolution begins with authority-key matches under type and date constraints. Suggest string and geographic candidates for ambiguous cases. A reviewer records rationale, evidence and ability to reverse a merge. Relationships have typed predicates such as `reported_receipt_from`, `appointed_by`, `voted_on` and `contracts_with`. Keep identity, co-mention, filed claim and verified relationship as distinct states. A useful graph view would let someone follow a committee to its filing and original page, then independently inspect a vendor’s procurement records without implying causation.

## Integration contracts

- **Public evidence ingest.** Version an envelope with producer, schema version, source key, fetched timestamp, document SHA-256, source URL, scope, visibility and retrieval state. Store the original minimally transformed observation. Re-fetching identical bytes or replaying a batch is idempotent. Revisions add a record linked by supersession.
- **Reviewed finance import.** Export a source snapshot identifier, documented grain and counting policy, evidence locators, selected amendment, flags and coverage. Reject unresolved treatment in totals. Compare rows and cents against representative source views.
- **Legislative import.** Upsert public bill/action records by provider ID and jurisdiction/session. Version bill texts, honor provider license and freshness, and record collisions separately.
- **Public geography download.** Provide a signed or checksummed edition with authority, date, CRS, geometry IDs, assignment candidate and quality metrics. A precinct intersecting multiple targets gets multiple coverage rows or a split marker. Use an area-appropriate projection for overlays. Label overlap methods and unknown shares. Route the artifact into the authorized workstation for any voter-file joins.
- **Workspace read interface.** Candidate endpoints for an eventual internal API include `GET /v1/issues/{id}/timeline`, `GET /v1/documents/{id}/versions`, `GET /v1/coverage`, and `GET /v1/reviews`. The UI uses scoped record IDs and pagination. Canonical locators remain valid across revisions. Search is filtered by visibility before evidence retrieval.

## Interface and adjacent capabilities

The issue page starts with chronology and current status. Selecting a row opens an evidence drawer with source, version, excerpt, original page and coverage. The research queue groups source failures, ambiguous matches, revisions and coverage gaps by priority. A weekly digest draft links each statement to a source. A corrected export can point back to affected notes and reports.

Add procurement through award-to-action records, media through attributed and dated snapshots, a stakeholder directory through institutional roles and time ranges, and a records request tracker through internal status and authorized correspondence. Add a public participation calendar from official sources and keep links to the official agenda and submission instructions. Track search history and unresolved questions as part of institutional memory. A research assistant should answer questions from citations and admit evidence gaps. Independent modules can be tested using the same evidence contracts.

A generic agenda digest is available from other services. Grass Engine Universe earns its maintenance cost when a routine user can trace a public decision across sources, distinguish amendments and coverage gaps, and hand the work to a colleague weeks or years later. Test that with one issue before adding another application surface.
