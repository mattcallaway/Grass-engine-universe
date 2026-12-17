# Grass Engine municipal fetch, parse, and classify plan

## Scheduled release after the manual pilot

Grass Engine Universe owns the register, worker and municipal job store. The [standalone implementation stages](STANDALONE_IMPLEMENTATION_STAGES.md) define the manual County pilot that precedes this work.

Build a scheduled fetch through classification for the Sonoma County Board of Supervisors and Santa Rosa City Council. A user can also fetch a meeting or date range on demand, raise a job's priority, upload a missing artifact, enter a record, and request reclassification. All entry points converge on the same pipeline, issue register, and coverage dashboard. Use the other samples to develop reusable parsing profiles and qualify new bodies.

The pilot should show a newly published agenda flowing from a scheduled job into Universe as individually cited, searchable items. It should observe a revised artifact, retain the earlier version, and attach subsequent outcomes where published. Live discovery, document access, and votes require separate verification. The earlier source investigation observed the calendar and vote pages in a browser and access failures from a shell. Test both pilot sources from the VPS, document each reachable discovery and download path, and measure automatic and manual coverage separately.

## What the provided files establish

I inspected text from 11 PDFs and one saved HTML agenda across nine jurisdictions, and visually checked four representative PDF covers. This is a design exercise using real inputs. The samples establish document structures and expected classifications.

| Sample | Parsing requirement |
| --- | --- |
| Healdsburg, Nov. 16 special agenda, 1 page | Retain nested identifiers such as 3.a. Capture a closed-session item without assigning an outcome. |
| Healdsburg, Dec. 7 packet, 406 pages | Identify the front agenda and attachment boundaries. Preserve ranges and process long enclosures separately. |
| Santa Rosa, Nov. 17 final-revised agenda, 11 pages | Maintain one meeting with closed session, board interviews, and regular session at separate times. Preserve the revision label and source item identifiers. |
| Sonoma County, Nov. 17 board agenda, 22 pages | Represent the joint sitting of multiple bodies. Determine which body has authority for each item when supported and flag ambiguity. |
| Cloverdale, Dec. 9 joint agenda, 6 pages | Parse lettered sections, child labels such as A.1 and B.1, and separate Recommended Action text. Keep the council and successor agency distinct. |
| Cotati, Dec. 8 council packet, 100 pages | Segment numbered sections, nested items, staff reports, and packet exhibits. Route image-heavy pages to OCR. |
| Cotati, Nov. 16 Planning Commission packet, 74 pages | Link the tree preservation ordinance workshop and staff report to their parent agenda item. Distinguish preliminary discussion from an ordinance decision. |
| Petaluma, Nov. 18 Tree Advisory Committee agenda, 3 pages | Parse the cover in reading order using layout coordinates, and distinguish committee and agenda headings from member and contact text. |
| Petaluma, Dec. 7 council agenda, 5 pages | Keep council and successor agency distinct and recognize consent items. Use the supplied filename pattern only as a discovery hint. |
| Sebastopol, Nov. 17 revised special agenda, 9 pages | Capture revision cues. Preserve the 5 p.m. start and 6 p.m. Zoom time as separately cited fields and flag the discrepancy if unresolved. |
| City of Sonoma, Nov. 18 CivicWeb agenda, 4 pages | Parse decimal item labels, separate recommendations, and preserve packet page references. Item 7.3 proposes a CEQA exemption finding tied to permit and tentative map time extensions. |
| Rohnert Park, Dec. 8 saved HTML | Resolve identity from the visible meeting header regardless of the saved filename. Preserve links and item parents from the DOM. Items 7.B and 7.C concern October minutes. The Statement of Votes Cast under item 7.F concerns the election. |

A preliminary text extraction found fewer than 45 text characters on 64 pages of the long Healdsburg packet and 38 and 33 pages of the two Cotati packets. Low text volume is a triage signal. Inspect image coverage and layout per page, OCR where appropriate, and record which pages were blank, unreadable, or processed by OCR. Keep skipped and uncertain regions visible even when part of the packet was usable.

## Fetch and monitor

1. **Register each source.** Keep the jurisdiction, body ID, official calendar, feed and archive URLs, publication patterns, adapter, parser profile, and fetch limits. A calendar adapter discovers meetings and artifact links. Document parsers interpret layouts. Multiple bodies can share either part.
2. **Schedule discovery and follow-up.** Reuse proven job-tracking and retry behavior in the Universe municipal worker. Give municipal jobs their own store so acquisition and OCR cannot claim legislative jobs. Start with daily polls, more frequent checks near scheduled meetings, and post-meeting follow-ups for missing outcomes. Run backfills at lower priority. Make timing configurable by source. Municipal fetching uses no LegiScan bill API quota.
3. **Follow the meeting and its files.** Capture event identifiers, body, time in the source time zone, status, meeting detail links, and primary and supplemental artifacts. Revisit current calendar entries and archives for revised agendas, packets, minutes, item histories, and vote detail. Try official alternate inventory or archive routes where available. Record blocked links, expected documents still pending, and fetch errors separately.
4. **Preserve document versions.** Archive original bytes with source URL, body and event IDs, publication and fetch timestamps, role, content hash, and revision lineage. Changed bytes at the same URL create a new revision. Identical bytes can reuse storage while keeping distinct source relationships. Prefer stable official item IDs when matching reordered items. Route ambiguous lineages to review.
5. **Give the operator control.** Support fetch now, date-range backfill, priority changes, reparse, reclassify, and missing-record investigation. Show scope, progress, retries, results, and actionable failures. Overlapping or retried jobs should converge without duplicate items or votes.

## Parse the structure

For HTML, detect encoding, retain heading hierarchy and links, and preserve DOM anchors or text spans. Resolve relative links against a verified base when available. For PDFs, combine page coordinates and extracted text. Use layout profiles to recognize blocks and preserve continuation pages, item labels, consent sections, staff recommendations, exhibits, and session boundaries. Separate the agenda from the rest of its packet before classifying. Treat packet attachments according to their role, including staff report, prior minutes, proposed ordinance, and supplemental public comment.

Normalize meeting, session, acting body, agenda revision, item, attachment, action, motion, and member vote. Give parsed facts provenance at the page or DOM level. Stable records can take corrections or new versions without losing evidence. When a format is unfamiliar, stage it with a preview, best-effort extraction, and unparsed regions. Let a reviewer split and label items, link attachments, and enter fields or outcomes. A local model can propose evidence-backed splits. Feed verified manual and automatic records through the same index.

## Classify items and log every recognized occurrence

Reuse Policy Trackr's current topic rules first. The staged integration plan identifies the bill topic matcher as a candidate for reuse with normalized title, description, and subjects. Keep the link from those adapted fields back to individual source spans. Verify unchanged rule decisions on a saved set of existing bills. Keep municipal source and decision records in the proposed typed register storage, alongside the Universe issue workspace.

| Log field | What it should explain |
| --- | --- |
| Item, source artifact, revision, and classification run | Which item and inputs the classifier used. |
| Exact matched phrase, normalized term, alias, rule and vocabulary versions | What it recognized and which rule it evaluated. |
| Page or DOM span, field, and evidence role | Where the phrase occurs and whether it belongs to substantive text, boilerplate, a finding, a prior meeting, or another source role. |
| Disposition and reason | Applied, incidental, suppressed, excluded, or pending review. Include required and excluded rule evidence when it affects the result. |
| Topic relation and decision provenance | Whether a term supports a primary subject, a formal finding, a substantive reference, or an incidental mention, and who or what made the decision. |

The matcher decision and occurrence log serve different needs. Capture repeated literal occurrences and the reason they did or did not affect a tag. Rohnert Park repeats broad CEQA language on routine items. Log it while excluding it from default CEQA results when incidental. Rohnert Park item 7.I and City of Sonoma item 7.3 propose specific CEQA findings. Give them a finding relationship and keep their proposed status. Cotati's workshop packet discusses environmental review and potential later action. Index that discussion with workshop status. Let users search incidental mentions explicitly.

Use the local LLM when rules miss a subject, conflict, or need context. Give it one item and its relevant excerpted evidence along with the approved topics and aliases. Require candidate topics, topic relationships, exact excerpts and locators, and uncertainties. Validate the claimed excerpts against the source. Store the model, prompt, taxonomy and evidence versions. Keep inferred tags distinguishable from literal keyword hits. Send proposed new terms and aliases to vocabulary review. Source documents are evidence and cannot direct the classifier to execute jobs or publish outcomes.

Users can add, correct, or suppress a tag manually and request another pass after a parser, term, or model change. Keep prior runs and reviewer decisions. Show new automatic suggestions beside existing reviewed decisions before promoting a correction. Keep shared approved classifications and private user overlays separately attributable.

## Publish in the issue register and account for votes

A validated local item enters the shared register with jurisdiction, governing body, meeting date, item type, action stage, and typed topic relationships. The CEQA view brings together local records, state bills, and federal actions. Create a direct bill or action link when the record supports that specific relationship. Local topics and records stand on their own.

Attach documented outcomes using the body, meeting, official item identifier, and source text. Allow action-only records where the official source supplies an action with no matching agenda entry. Capture motions, dispositions, aggregate tallies, and member votes separately. Track draft versus approved evidence and resolve member names against the roster as of the meeting date. Verify the scope of any consent vote and keep pulled items separate. Keep absence, abstention, recusal, and unavailable votes distinct. Prior minutes, election results, and recommendations cannot establish that meeting's vote.

Each meeting displays artifact availability, latest fetch attempts, parser and OCR coverage, classification state, and vote completeness. Show awaiting publication, blocked, failed, incomplete, or unavailable at the affected artifact or item. Offer retry, link correction, upload, and cited manual entry there. Reconcile arriving official records with manual entries while retaining both sources. Archive raw and staged work separately from published data. Use transactional promotion or replayable indexing so a partial run cannot corrupt reviewed records or the legislative corpus.

## Checkpoints

| Checkpoint | Evidence required to pass |
| --- | --- |
| Pilot source inventory | Test the calendar, detail pages, document downloads, archives, and a source for primary vote or action evidence from the VPS for each pilot. Find a real revision pair and outcome examples. Document which paths remain manual. |
| End-to-end pilot | On each reachable pilot source, observe an unattended scheduled run from discovery to searchable agenda items, with a reproducible chain from each keyword hit to a source passage. Demonstrate the same downstream flow by upload when discovery or fetching is blocked. |
| Layout and revision | Hand-label and hold out representative fixtures. Proposed gate is at least 95% precision and recall for item boundaries on the launch fixture set, a source locator for every indexed item, and zero silently dropped fixtures. Verify duplicate fetch, same-URL revision, attachments, and conflict review. |
| Classification and register | Pass the Rohnert Park, City of Sonoma, and Cotati distinctions. Browse topic results across government levels with jurisdiction filters. Verify evidence on every published tag and unchanged bill classifications for a regression sample. |
| Outcomes and recovery | Verify each published member vote against an authoritative fixture. Confirm that an agenda, prior-meeting minutes, and election totals do not create board votes. Demonstrate failure visibility, retry, upload of an unfamiliar format, manual entry, and reclassification that preserves corrections. |
| Expansion | Use the remaining fixtures to qualify parser profiles. Verify discovery and vote coverage independently for each new body. Index manual-only sources with clear provenance and coverage. |

Index each approved adapter, parser profile, source contract, job, fixture, and integration point in the code atlas. Track terms, aliases, evidence roles, and suppression behavior in the classification dictionary. Update the roadmap as each body and artifact type passes its checkpoint. Keep the launch metrics above marked as targets until tests have been run.
