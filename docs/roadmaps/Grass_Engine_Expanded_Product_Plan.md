# Grass Engine Universe
## A living research workspace for North Bay politics

**Product goal.** Give a small team one place to follow an issue, elected official, PAC, stakeholder, public commenter or staffer across government decisions, public statements and campaign finance. Let a researcher ask the system to look deeper, return to the work later, and see what changed and what remains unresolved. Extend the existing [first-release roadmap](https://github.com/mattcallaway/Grass-engine-universe/blob/main/ROADMAP.md) with the capabilities below.

**First build.** Use Policy Trackr as the base. Reuse its Topic Inbox, Civic Tags and durable worker. Put cached state and federal actions and independently classified local actions in one searchable issue register from the first build. See the [LegiScan integration design](Grass_Engine_LegiScan_Ingestion_and_Classification_Design.md).

The product should answer three recurring questions. **What changed? What does the evidence establish? What should we look at next?**

## 1. Use the VPS cache as the legislative starting point

| Work | How it runs | Ownership and evidence |
|---|---|---|
| Use cached bills, texts, actions and votes | Read a consistent snapshot or approved export from Policy Trackr on the VPS. Import by provider identifier and session. | Policy Trackr owns the source cache. Grass Engine owns its searchable projection, import log and coverage. |
| Refresh legislative data | Reuse the existing scanner’s refresh path once its current behavior is verified. Grant one scheduler responsibility for refresh and budget new requests by operation and source. | Track request counts and remaining allowance where available. Let an operator authorize a bounded backfill. Carry forward the last successful cache during outages. |
| Download municipal materials | VPS cron scans official calendar and meeting pages without a municipal API. Staff can upload or link a manually obtained PDF, packet, minutes, video link or transcript. | Keep body, meeting date, document type, publisher URL or acquisition note, retrieval date, and content hash. Manual entry uses the same evidence and review workflow. |
| Process and cross-reference | The app runs scheduled jobs for extraction, OCR when needed, revision checks, indexing, matching candidates, watch updates and research tasks. The existing LegiScan classifier handles topic rules and tags after local records are adapted. The local model can supplement classification and draft summaries. | Keep a job history showing what ran, what changed, what failed, and what needs review. Preserve the source and exact page, item, transcript timestamp or roll call. |

A cached bill lookup, dashboard search or digest should make **zero LegiScan API calls**. A missing roll call or text becomes a visible coverage gap with a reason and optional refresh request. A routine job can pull incremental updates independently. Define an API budget after reviewing the live scanner, cache and account. The VPS and local model arrangement remains configurable.

Manual municipal collection uses zero LegiScan quota. Build it as an ordinary intake path from day one, including a queue that says which minutes, revised packets or attachments someone needs to fetch. Show last checked, last successful capture, and what the source actually covers. Preserve previous versions even when a municipality replaces a PDF at the same URL.

## 2. Put one evidence model underneath every profile

The elected-official roster provides the person, office, body and dated term. The shared catalog then connects five kinds of records.

| Record | What the workspace keeps distinct |
|---|---|
| **Decision** | Scheduled item, staff recommendation, motion, amendment, vote, outcome, adopted text and implementation date. Record a member vote only where attributable. |
| **Statement** | Who said what, in what capacity, at which venue, and when. Capture an attributable quotation or a clearly labeled paraphrase with a page, item or timestamp. |
| **Campaign finance** | Donor-side or recipient-side observation, committee, beneficiary, support or opposition, filing revision, reporting window, and counting treatment. |
| **Public participation** | Testimony, written comments, endorsements and coalition letters. Record who spoke or signed, whether they represented an organization, the policy target and the position as evidenced. |
| **Institutional role** | Elected term, staff assignment, affiliation or committee role with source and effective dates. A person can have multiple roles at one time. |

Cross-level policy tracking follows a concrete workflow. A local elected official can vote on a city resolution concerning a state bill, speak about the bill at a regional body, and publish a statement. A state legislator can comment on a regional issue without having cast a relevant vote. Each event has its own attribution and source. Connect each to the regional issue, and to the bill when there is an explicit reference or a reviewed link. A mention of a subject does not establish a position. Presence at a meeting does not establish a vote.

The dashboard shows these records on one timeline. Selecting a row opens its source, version, exact locator, and review state. A PAC page can follow contributions and independent spending. A staffer page shows public professional roles and attributable work. An organization page can show who testified on its behalf and how its public positions changed. The same record can appear in several views without being counted several times.

## 3. Let users follow anything with a defined scope

A **watch** is a persistent subscription to a person, PAC, committee, organization, issue, subject, bill, jurisdiction or saved search. The user chooses scope, sources, time window and change types. They can rename a topic, add aliases, exclude false matches, pause it or subscribe to a digest.

A custom issue starts with a question or short definition. Add seed records, policy terms, exclusions, jurisdictions, people and agencies as research develops. A watch for “leaf-blower policy” might also cover “small off-road engines” and “landscape equipment,” while excluding documents about unrelated engines. A watch for a PAC can follow a verified committee ID, its disclosed beneficiaries and selected reporting windows.

New material lands in an evidence inbox with a reason it matched. Alerts can distinguish an upcoming hearing, a revised document, a newly reported payment, and a finding that changed because of an amendment. Let users pin, dismiss or request review. Keep immediate alerts for time-sensitive events and let people set a digest cadence for the rest.

## 4. Make “look deeper” a durable research workflow

From any issue, person, committee or record, a user can ask a follow-up such as:

- Which North Bay councils took formal action on this bill, and which only discussed it?
- What did state legislators who represent Sonoma say about this local project before and after the budget vote?
- Trace this PAC’s independent spending across filings and show which transactions could be duplicates.
- Gather the public positions of trade associations and labor groups on this ordinance, including changes over time.

The app saves the question as a research case. It records scope, sources to check, relevant prior work and allowed resource use. It starts with the existing corpus, lists coverage gaps, and can queue bounded background checks against approved sources or add manual acquisition tasks. The researcher can see the search history, evidence, contradictory records, unresolved leads and the next check.

Every case has a **living research brief**. Findings link to source records and have comments, owners and review history. Proposed findings stay drafts until reviewed. A new record can reopen a question, show why it matters, and preserve the previous conclusion. Let users subscribe to the brief, run it again, export a cited version, or hand it off to a colleague.

The model proposes searches, extracts possible statements, tags issues, summarizes differences and drafts cited briefings. Structured data retrieval and deterministic rules handle dates, official roll calls, identity identifiers and finance counting. The app checks citations against stored passages. People resolve uncertain identities and approve consequential findings.

## 5. Design the voter-file feature as a local companion

Create an authorized desktop workflow for researching whether an individual contributor, stakeholder or public commenter appears in the voter file. The shared VPS passes public evidence identifiers and allowed as-filed fields to the local workflow. The voter file and match results remain in the authorized local environment. Users can track a voter as a local research subject, with linked public evidence and private notes stored locally.

| Step | Handling |
|---|---|
| Select public record | Choose an individual contributor, stakeholder or commenter with an attributable public source. An organization gets a separate organizational record. |
| Find candidates locally | Use data available for the authorized workflow. A shared name alone creates a possible match. When records lack useful disambiguators, mark them unresolved. |
| Review possible match | Show candidate matches and reasons for ambiguity locally. Record confirmed, rejected, ambiguous and insufficient-evidence states along with the reviewer and date. Support correction and reversal. |
| Keep the shared side useful | Keep public profiles and source-linked facts on the VPS. The local companion can show them next to the authorized local record without syncing voter identities, identifiers, contact details or match decisions back to the shared service. |

Treat this as a separate workstream with its own access and workflow decisions. Validate the applicable data-use permissions before bringing real records into a pilot. Test the workflow first with synthetic fixtures, including same-name people, incomplete addresses and changed names. This workstream is distinct from precinct scoring and does not depend on contest data.

## 6. Delivery sequence and proposed checkpoints

| Stage | Main deliverable | Proposed acceptance check |
|---|---|---|
| **1. Evidence foundation and issue register** | One searchable issue across cached state and federal actions and local decisions. Manual intake, cron-driven municipal calendar discovery, and local records classified through the existing engine. | Repeat import without duplication. Find a standalone local decision alongside independently classified state and federal records. Filter by authority and action type. Verify that a local decision remains searchable and watchable with no crossover. Dashboard reads and municipal jobs make zero LegiScan calls. |
| **2. Profiles and deeper issue coverage** | Three sourced profiles and one live Sonoma issue with votes, documented statements, support and relevant campaign finance. | Test an official statement with no vote, a local resolution referencing a state bill, and a revised packet. Each displays the right event type and points back to its own source. |
| **3. Watches and job operations** | Follow a person, PAC, organization and custom issue. Run scheduled intake, classification and digests. | A changed record appears once in the appropriate watches. A failed fetch or delayed minutes entry becomes a visible task. The UI remains usable through an inference outage. |
| **4. Research cases** | “Look deeper,” a source worklist and a versioned research brief. | A second researcher can reproduce a sample conclusion, identify every checked source, understand unresolved gaps, and continue the work without a separate briefing. |
| **5. Local companion pilot** | Local-only followed people and reviewed identity matching. | Synthetic ambiguous matches require review. Confirmed and reversed test matches leave an audit trail. Verify that shared storage, logs and model inputs receive zero voter-file fields or match results. |
| **6. Expansion** | More bodies and document types, public research packets, implementation follow-up and regional comparisons. | Expand by body and record type with posted coverage measures. Verify one issue from proposal or authorization through spending or implementation evidence. |

In the pilot, measure **time to primary evidence, time to detect a meaningful change, coverage gaps resolved, and time a second researcher needs to resume a case**. Retain the earlier roadmap’s roster, source accuracy and finance reconciliation checkpoints.

## What this could grow into

- **Regional policy memory.** See which cities adopted a policy, which changed the language, how their actions related to a state bill and what happened after adoption.
- **Pac and stakeholder histories.** Follow an organization’s public positions, coalition activity, filings and testimony across issues. Each relationship has its own scope and evidence.
- **A decision-to-delivery tracker.** Follow a policy or promise through funding, contracting, implementation and reported outcomes. Surface the next expected milestone and which public body owns it.
- **An agenda for the week.** Turn followed issues into a staff briefing with upcoming decisions, changed recommendations, comment windows, leads and source links.
- **A shared research desk.** Detect when staff are duplicating searches, let people assign gaps and review draft findings, and build a reusable record of what an organization learned over several years.
- **Briefings that correct themselves visibly.** When a filing or official record changes, flag the affected statements and reports for review and retain the earlier versions.
- **Public evidence packs.** Publish a selected, reviewed timeline with original records, a coverage statement, open questions and a durable citation manifest.
