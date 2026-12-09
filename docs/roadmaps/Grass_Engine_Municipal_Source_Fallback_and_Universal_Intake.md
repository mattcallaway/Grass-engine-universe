# Grass Engine municipal source fallback and universal intake

This extends the County and Santa Rosa calendar specification. **Run automatic discovery and manual intake through the same evidence pipeline.** An entire municipality can be manual, a capable portal can have a gap in one year, and one meeting can have an automatically discovered agenda and manually supplied minutes. Track coverage by body, period and document type. Do not make the publication platform a condition of inclusion in the shared issue register.

## What worked in the source investigation

| Source | Observed result in this environment | Use in Grass Engine |
|---|---|---|
| Santa Rosa Legistar | Calendar GET returned HTTP 403. Prior browser inspection verified the calendar, meeting items and named vote detail surfaces. | Test the official page flow on the VPS. Keep it the preferred source of Legistar item and action IDs when accessible. |
| [Santa Rosa Granicus archive](https://santa-rosa.granicus.com/ViewPublisher.php?view_id=5) and its [agenda RSS](https://santa-rosa.granicus.com/ViewPublisherRSS.php?mode=agendas&view_id=5) and [minutes RSS](https://santa-rosa.granicus.com/ViewPublisherRSS.php?mode=minutes&view_id=5) | Three direct HTTP 200 responses. Both XML feeds parsed. Agenda had 101 entries and included a preliminary December 15 agenda with event ID 4632. Minutes had 100 entries and included November 17 clip 3764. The November 17 agenda and minutes viewer links returned 403 on direct requests. | Use feeds for discovery and update signals. Fetch linked records where available. If a document fails, open a precise manual intake task rather than counting the feed record as a downloaded agenda or approved minutes. |
| [County Legistar](https://sonoma-county.legistar.com/Calendar.aspx) and [County Granicus archive](https://sonoma-county.granicus.com/ViewPublisher.php?view_id=2) | Legistar calendar GET returned HTTP 403. Granicus archive returned HTTP 200 on an initial direct check, then a follow-up timed out. Earlier browser inspection verified Legistar’s documents and named votes. | Evaluate Granicus listing coverage and current document links on the VPS before relying on it for automatic County intake. Keep manual acquisition available. |
| [Cloverdale Council Agenda Center](https://www.cloverdale.net/AgendaCenter/City-Council-1/) | Direct calendar GET returned HTTP 200. The published April 22, 2026 entry links a [Previous Versions page](https://www.cloverdale.net/AgendaCenter/PreviousVersions/_04222026-1408) and the [current agenda PDF](https://www.cloverdale.net/AgendaCenter/ViewFile/Agenda/_04222026-1408). The web reader retrieved the PDF. | First document-first adapter fixture. Follow publisher version links as well as monitoring same-URL replacements. |
| [Healdsburg Council Agenda Center](https://healdsburg.gov/AgendaCenter/City-Council-7/) | Direct general Agenda Center GET returned HTTP 200. The web reader verified posted council packet links. The sampled packet did not open through that reader. | Second fixture for the same CivicEngage adapter. Verify actual packet and minutes bytes on the VPS. |

HTTP results are observations, not guarantees about the VPS or future availability. A feed title or publication date is a discovery signal. Verify the official body, meeting date and time, document status and any actual action from the source. Santa Rosa’s RSS case shows why both discovery and document retrieval need their own health indicators.

## Fallback order for scheduled intake

1. **Use the official calendar and meeting page where accessible.** Fetch the issued agenda, minutes, attachment and vote links through a supported page client. Validate the returned content. Preserve source-native IDs when available.
2. **Use a separately published official feed or archive.** Run the Granicus RSS and public listings as discovery inputs. Follow their issued links. Persist feed IDs, event IDs and clip IDs as aliases. They are not interchangeable with Legistar IDs. Reconcile across feeds using verified body, full meeting date/time, meeting kind and source URLs or document hashes. A same-day special meeting needs its own identity. Uncertain matches go to review.
3. **Use official notification or clerk intake.** Rohnert Park publicly lists agenda posting notifications. A designated team mailbox could forward alerts, attachments or links after it is configured. Allow a clerk portal link, official public bulletin or clerk-supplied file. An alert can create a pending acquisition task even when it contains no retrievable document.
4. **Create or update a manual intake task.** Record body, known meeting, requested artifact, date, suggested official location and the failure observed. An upload or pasted record can resolve that slot. Keep upcoming agenda, draft minutes, approved minutes and roll call statuses separate.

An unattended browser is an option for ordinary public site controls where the VPS can access them and the publisher permits use. If an endpoint denies access, keep the result visible and try a separately published authorized source or manual intake. Avoid relying on a consumer browser session for production. Third-party indexes can suggest leads. Check the primary source before publishing an official action or named vote.

## Municipal rollout beyond the two pilots

| Source or family | Municipalities and observed entry points | What still needs verification |
|---|---|---|
| CivicEngage Agenda Center | [Cloverdale](https://www.cloverdale.net/AgendaCenter/City-Council-1/), [Healdsburg](https://healdsburg.gov/AgendaCenter/City-Council-7/), and [Cotati](https://cotaticity.gov/AgendaCenter). These Agenda Center entry points were reachable in source checks. | Start with Cloverdale and Healdsburg. Test packet PDFs, minutes, amendments, archive paths and dates. For Cotati, confirm which body and time range are published in Agenda Center versus any separate provider. |
| Granicus / city archive | [Windsor source page](https://www.townofwindsor.ca.gov/721/Agendas-Minutes-Videos) and [Granicus archive](https://windsor-ca.granicus.com/ViewPublisher.php?view_id=6). [Rohnert Park Meeting Central](https://rpcity.ca.gov/129/Meeting-Central) and [Agenda Center](https://www.rpcity.ca.gov/AgendaCenter). | Test the archive’s document links, feed fields, current and older coverage, official alert payloads, and the split between council and other bodies. |
| City calendar and linked files | [Sebastopol City Meeting Calendar](https://www.cityofsebastopol.gov/your-government/city-meeting-calendar/) returned HTTP 200. | Test revised documents and historical links, including embedded text versus PDF-only items and availability of approved minutes. |
| CivicWeb | [City of Sonoma portal](https://sonomacity.civicweb.net/Portal/) returned HTTP 200. | Inspect council listing, stable meeting and document IDs, packet and minutes access, and behavior for revisions and closed sessions. |
| Swagit and municipal record sources | Petaluma’s city meetings entry point returned 403 in the direct check. Its [December 7 City Council Swagit event](https://petalumaca.new.swagit.com/events/50849) returned HTTP 200. | Verify where the City publishes approved minutes and downloadable agenda material. Video and agenda markers can support discovery without establishing official individual votes. Keep clerk upload available. |

Onboard by **governing body and record family**. A municipality can be live for agendas with minutes on manual intake. Record source URL, adapter type, feed or page fields, example IDs, last success, expected coverage period and owner for manual gaps. Test a regular meeting, one amended packet, one approved minutes record, and one item with and one without named votes. Model the absence of a source as a coverage state. Publish the roster and source entry even when none of the municipality’s portal automation is ready.

## Universal intake for familiar and unfamiliar material

Make intake a standalone Streamlit page, with quick upload available from a body, meeting, issue or research case. Accept one or many files, source links and pasted text. Support selectable and scanned PDFs, images, HTML, office text, spreadsheets, CSV and text or subtitle transcripts in the first supported-format list. Accept video or audio links as source references, and ingest a transcript when one is available and authorized. Plain text and manual metadata are an escape hatch for unsupported formats. Preserve the original bytes or link and source context while extraction is pending.

| Step | Expected structure | Unfamiliar or unexpected input |
|---|---|---|
| **Receive** | A known meeting or template supplies jurisdiction, body, dates and document role. | Save a source record with missing metadata explicitly marked. Offer role, date, body and meeting guesses with reasons. A user can select other or unknown, create a missing body, split a bundle or assign a research owner. |
| **Extract** | Use a known parser and versioned field map. Keep pages, rows and headings. | Detect format using bytes. Try generic text extraction or OCR. Preserve sheet names, row numbers, page boundaries and raw values. Unsupported, encrypted or unreadable files stay visible with a text/CSV replacement path. |
| **Map** | Normalize agenda items, motions, votes, statements or other supported record types. | Preview fields and candidate records. Let staff map columns or mark page ranges. Save a reviewed mapping as a reusable import preset. Keep unmapped values in source observations. A new structured record type can be added later and replayed from the same artifact. |
| **Classify** | Reuse Topic Inbox rules and Civic Tags on titles, summaries and evidenced spans. | Classify the document or spans even when no domain parser fits. Users can apply or lock existing tags, create an issue, or request a topic proposal. An unfamiliar document type can carry a verified topic. Support reviewer decisions and later reclassification by scope or rule revision. |
| **Cross-reference** | Use source-issued IDs and explicit references to link the correct meeting, item, official or bill. | Suggest candidate links from body, date, record text and aliases. Use evidence and review for ambiguous matches. Staff can create a new independent subject or leave the relationship unresolved. |
| **Publish** | Confirm supported facts into the shared issue register with source locators. | Publish approved searchable evidence when warranted. Add structured decisions or votes only with sufficient evidence. Show coverage state and uncertainty. Keep working notes and restricted submissions within their authorized workspace. |

An uploaded resident group letter can be classified under a local issue immediately after authorized review. If it mentions a city project, offer that project as a candidate link with an exact quote. The same attachment could contain a meeting agenda, testimony, and a spreadsheet of public comments. Let staff split those into evidence segments with separate roles and metadata. None becomes an official vote through classification alone. A later upload of approved minutes can resolve the decision and vote, with a new citation and review history.

Use a stable artifact ID and content hash, with distinct document versions, source observations, evidence locators, topic assignments and candidate relationship records. A batch should return an itemized result with searchable, review required, duplicate, partially extracted and failed items. Keep original intake, field mapping and rule versions for safe replay. Preserve manual locks and acceptance history when a better parser or taxonomy becomes available.

## Release requirement — visible gaps and a way to fix them

A failed fetch, partial extraction, unavailable vote and failed classification must be visible on the affected record and in the coverage queue. A user who browses a decision should be able to understand its coverage without going to an admin screen. A failed scheduled run also appears on the source’s coverage view. If a discovery scan fails before it can identify the affected meetings, show a source-and-date-range gap, retain previously captured records and label their last successful check.

| User-facing status | Display and recovery |
|---|---|
| **Awaiting publication** | Show the expected document or field, the official source checked, the last check and the next retry. Offer an upload if an official copy is already available. |
| **Source unavailable or fetch failed** | Show what could not be fetched, a short reason such as access denied or temporarily unavailable, last successful refresh and any earlier usable copy. Offer **Retry**, **Add official link**, **Upload evidence** and **Enter from source**. |
| **Received, extraction incomplete** | Show the file and the affected pages or fields. Offer **Retry extraction**, **Upload a clearer copy**, **Paste relevant text** or **Enter from source**. |
| **Outcome recorded, individual votes unavailable** | Show the recorded outcome and its citation alongside the explicit vote-coverage label. If an official record explicitly says a roll call was not taken, display that separately. Offer named-vote entry or upload with a citation. |
| **Classification pending, failed or needs review** | Keep the captured evidence searchable wherever its access scope allows. Show the classification state and offer **Retry classifier**, **Review suggestions** or **Classify manually**. |
| **Sources disagree** | Show each observation and its citation, preserve any earlier verified value with a visible conflict indicator, and let a reviewer reconcile the field. |

Do not render a blank vote cell or silently hide an expected field. Never turn an unavailable result into zero, an absence, or a vote position. Treat an operator’s explicit **not applicable** decision separately from missing or unknown, with a reason and provenance.

### Recovery from the record itself

1. **Enter from source.** Enter the action or named votes and attach an official link, page, table row or transcript locator. If the source cannot yet be cited, save the entry as an internal draft for review. Record the entered text, editor and time.
2. **Upload evidence.** Attach a file to the existing gap or record, then run the standard extraction and classification jobs. Explain whether the upload filled the requested field or provided additional evidence only.
3. **Add a source or paste a passage.** Fetch the official link where accessible or save the excerpt with attribution and location. Retain it as an observation that can be compared with later publisher data.
4. **Classify automatically where possible.** Route uploaded, pasted and manually entered material through the existing topic classifier using the same rules and evidence identifiers as scheduled intake. A user can accept or edit suggestions, assign or create a topic manually, or keep evidence visible as unclassified. Manual choices retain their locks and review history. The classifier assigns topics and suggests links. Vote positions require source-backed extraction or entry.
5. **Resolve the gap with a reviewable event.** If new evidence confirms a manually entered value, attach its citation to the same record. If it conflicts, create a review task and preserve both observations. Keep an exportable history of the failure, attempts, source, corrective action and resolution.

Every failed, partial or overdue job must end or pause in a visible state with a reason and retry information. Deduplicate repeated failure notices by source, field and record or date window. Raise a new notice for a material change or overdue gap. Show unresolved issues on the record and in filtered views and exports where the field is expected.

### Acceptance checks

- Simulate a blocked vote page. The known motion and outcome remain available, member votes show as unavailable, and a recovery task appears with upload and manual-entry actions.
- Upload official minutes that fill the gap. Verify that automatic extraction and classification are attempted, the reviewer can fill any remaining fields, and the verified votes point to the uploaded source.
- Simulate a classifier outage. The user can find the evidence and classify it manually. A later retry does not overwrite the manual decision.
- Replay a failed scan, a conflicting source and a subsequent successful fetch. The app preserves earlier history, avoids duplicate notices, and flags the conflict for review. A failed calendar scan never appears as a verified empty meeting list.

## What still needs to be built and measured

1. **VPS source preflight.** Test calendar pages, RSS, archive, exact document links, and named-vote pages under the deployed worker identity. Record status, redirects, media types and actual coverage. Classify feeds and archives as discovery-only until sample artifacts pass.
2. **Source adapters and one intake pipeline.** Build the Legistar adapter from the existing spec, a Granicus discovery adapter and CivicEngage document-first configuration using Cloverdale and Healdsburg. Keep one classification and evidence path for scheduled and manual records.
3. **First-class coverage queue.** Show inaccessible, manual requested, received, draft, final, verified and incomplete states. Distinguish failed fetches and unlocated records from successfully captured artifacts. Make owner, retry or replace, and missing input available from the same screen.
4. **Acceptance fixtures.** Verify a feed that succeeds while its attachment fails, a manual upload that fills the gap, a revised agenda with multiple publisher versions, a stacked PDF packet, a scanned minute, an unmapped spreadsheet and an unsupported file. Verify that automatic and manual copies deduplicate without discarding provenance, and that incremental replay preserves earlier citations and staff labels.
5. **Operational reporting.** Publish separate discovery, document acquisition, extraction, classification and verified decision coverage for each body and period. Apply the pilot meeting-capture target to discovery, and report artifact and vote coverage separately. All municipal scenarios make zero LegiScan API calls.
