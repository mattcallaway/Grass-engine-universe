# Governance, MVPs and roadmap

This discovery document records earlier options. See the [current roadmap](../ROADMAP.md) for first-release scope and checkpoint order.

## Privacy and evidence standards

Assign a scope at intake. Public official records are eligible for the public evidence workflow after field-level review. Internal working notes and restricted source links use workspace access controls. Registration records and source-derived voter data stay in authorized local workflows. Because raw CSV rows are retained by CivicData, local backups and logs deserve the same treatment as the original data. Public boundary and certified-results artifacts can flow down to local tools. Review applicable voter-file use agreements, locality-specific records rules and downstream terms before sharing any other derived material.

Separate the official document, extracted observation, proposed relationship and reviewed assertion. Keep a citation bundle with origin, timestamp, immutable version and locator. Preserve amendments and decisions with audit history. Annotate source gaps, observed conflicts, incomplete extraction and as-filed ambiguity. Numeric claims should carry date, accounting basis and query/export version. Public claims with potential reputational consequences need human verification against underlying records. Give a correction a supersession link and identify affected exports and notes. Avoid putting private URLs, credentials and redacted fields in public material or inference prompts.

## MVP comparison

| Candidate | First user and value | Reuse and build | Validation and risks |
|---|---|---|---|
| A. Legislative and local government monitoring | Policy staff get upcoming work and changes in one place | Policy Trackr export plus two meeting adapters, document revisions and weekly digest | Availability and new revision detection across a whole meeting cycle. High recurring value when portal gaps are visible. |
| B. Political records and accountability | Researchers follow sources, filings and gaps | Sonoma schema, views and workbench as a starting point. Add reviewed import, evidence review and one external record type | Most differentiated, but broad expansion is accounting- and review-intensive. Test a bounded case with official page reconciliation. |
| C. Unified public intelligence portal | Staff explore cross-domain records without changing their current tools | Read-only public exports, source links, scopes, issue timeline and common search | Low integration risk, but a generic portal can become a collection of shortcuts. Test time to answer and citation quality. |

Start with **A** as the recurring task, with **C** as the thin interface and one limited **B** evidence slice. Keep the shared ledger an evidence projection until users establish whether deeper integration is worth maintaining.

## Phases and dependencies

1. **Baseline.** Confirm owner priorities, public visibility and repo/archive reuse. Pin revisions. Record source roles and compare launch paths. Capture pilot fixtures and choose one topic whose history crosses meetings, legislation or finance.
2. **Evidence foundation.** Freeze the first versioned document and provenance contract. Make duplicate and superseded records replayable. Build the intake and coverage concepts before adding AI.
3. **VPS pilot.** After implementation is authorized, stand up private deployment and restore test. Add County and Santa Rosa, reconcile a week of revisions, then validate a second portal family. Add an approved public legislative export and bounded finance export.
4. **Classification evaluation.** Determine local model placement, test backlog and private networking, compare against rules, and allow team review of drafts. Instrument queue health and model downtime.
5. **Product trial.** Research staff use one issue workspace through a meeting cycle. Measure time to locate a citation, revision detection latency, extraction review load and export corrections. Add political records intake and geography based on observed demand.
6. **Expansion.** Add the remaining municipal sources, then procurement and special districts when primary records are available. Reuse reviewed public components of PPG and allow local CivicData to import public crosswalks. Evaluate graph storage, vector retrieval and model expansion against measured needs.

UI ordering and prompt templates are reversible. Canonical identity shape, scope boundaries, amendment semantics and publication promises are costly to undo. Preserve adapter interfaces and raw evidence early.

## Decisions and risks

| Item | Interim decision | Evidence or decision still needed |
|---|---|---|
| Public launch | Private pilot with public-source material | Intended audience, which outputs can be published, and approval owners |
| VPS and model topology | Make placement configurable | Model engine, network, credentials delivery, capacity and actual uptime |
| Coverage promises | Report per-body and per-record coverage | Cadence, time span and exception obligations for each agency |
| API cost and legal reuse | Approved bounded exports first | LegiScan usage terms and plan, OAuth/account checks where applicable, upstream reuse and archival rights |
| Source and identity drift | Track snapshot versions and preserve aliases | Fixtures for revised IDs, electoral boundary changes and provider replacement |
| Misleading finance total | Validate against reviewed treatment and scoped filings | Agreement on canonical mappings and all unresolved overlap controls |
| Private or identifying fields | Approve allowlisted export by data class | Actual retention requirements, redaction review, backups and access owners |
| Staff capacity | Start with two sources and one issue | Weekly review and on-call ownership, tolerable coverage lag |
| Evidence retrieval scale | Full-text and relational search first | Benchmark cite retrieval and multi-hop queries with expected corpus |

Keep voter-level matching, inferred political relationships and autonomous publication outside the pilot. Keep provisional features documented with the acceptance condition that would change their status.
