# Grass Engine government directory build plan

## Scope and launch order

Build an authenticated Government Directory in Grass Engine Universe after the [manual issue-register pilot](STANDALONE_IMPLEMENTATION_STAGES.md). The directory answers who holds an office, who works for them, who runs a department or agency, who oversees it, and how to reach the right person or office. It stores public work contacts and links staff to the meetings, agenda items, and issue portfolios for which they are documented.

| Release | Coverage |
| --- | --- |
| County Board pilot | All five Board of Supervisors offices, their elected officeholders and staff, Clerk of the Board staff, and County Executive leadership. Inventory every department and agency in the reporting chain, including governance exceptions. |
| City pilot and county expansion | Santa Rosa and Windsor council seats, elected officials, dedicated staff where published, shared council staff, and management and clerk offices. Add county department and agency heads, deputies and named staff. Add the Sheriff-Coroner, District Attorney, Clerk-Recorder-Assessor, and Auditor-Controller-Treasurer-Tax Collector and their published office staff as independently elected branches. |
| Full municipal coverage | Cloverdale, Cotati, Healdsburg, Petaluma, Rohnert Park, Sebastopol, and Sonoma join Santa Rosa and Windsor. Add departments, boards and commissions, staff liaisons, and program contacts in each municipality. |
| Sacramento | Use a reviewed adapter for the legislative staff data available from Policy Trackr. Fill coverage for Capitol and district staff, committees and their published issue portfolios through the same source and review workflow. |

Track coverage for every expected office. An initial listing can have a verified shared contact while its named roster is partial. Continue adding named staff as their assignments and professional contacts can be sourced.

## Find records

1. **Create the source inventory by office.** Each jurisdiction gets a maintained list of official council or Board member pages, district team pages, clerk and manager pages, government directories, organization charts, agency leadership pages, and calendars. Assign each source the office IDs it can describe, the facts it can substantiate, its authority and refresh cadence, and an owner for unresolved gaps. A parser profile may be shared by multiple municipalities even when each has its own source configuration.
2. **Seed offices, then fill their seats and staff.** Use organizational charts and governing records to establish offices and reporting lines. Use current officeholder and staff pages for names, roles, and work contacts. Use appointments, sworn-in dates, or reorganization minutes for effective dates and changes in role. A meeting packet can supply the named staff contact for one agenda item. Turn that into a directory assignment only with supporting evidence.
3. **Extract structured observations.** Prefer visible directory entries, headings, mail links, phone fields and official contact-form URLs. Archive pages, PDFs and CSVs, then extract source locators with each fact. Apply PDF parsing or selective OCR if needed. A local model can suggest a mapping from a prose staff page to known titles and offices. Require exact evidence for names, relationships and contacts. Never construct an email address from a naming pattern.
4. **Resolve gaps with manual intake.** Allow a reviewer to add an official URL, submit a cited individual contact or upload a staff CSV. Show a preview with new rows, changes, duplicate candidates, and rejected rows. Fields should include office key, name, title, relationship, published work phone or email, source and effective or observation date. Manual intake uses the same validation and review path.

Useful initial sources are the [Sonoma County legislative calendar](https://sonoma-county.legistar.com/Calendar.aspx), [County appointment and oversight record](https://sonoma-county.legistar.com/ViewReport.ashx?Extra=WithText&GID=738&GUID=98569A6F-1B2A-43FB-A2C3-52D60E3E42CD&ID=6583908&M=R&N=Master&Title=Legislation+Details+%28With+Text%29), [Santa Rosa council directory](https://www.srcity.org/directory.aspx?did=112), [Santa Rosa staff directory](https://www.srcity.org/m/directory), [Windsor staff directory](https://www.townofwindsor.ca.gov/m/directory), and [Windsor Town Clerk role description](https://www.townofwindsor.ca.gov/287/Town-Clerk). Register verified direct district and department URLs as they are collected. Track access failures explicitly.

## Save records and evidence

Use the proposed `register.db` and existing municipal evidence archive. Share the municipal source registry and queue. Add a migration using Policy Trackr's `sqlite_schema.migrate_schema`. Keep the existing legislative `staff.db` and its imports under their current ownership. A read-only adapter projects the existing legislative staff, office and committee data into the directory using stable provider keys.

| Store | Required data |
| --- | --- |
| `people`, `offices`, `seats` | Stable IDs, jurisdiction, organization type, official title or seat label, and native provider IDs where available. People can have multiple jobs or terms. Offices and seats persist through vacancies. |
| `office_terms` and `staff_assignments` | Person, office or seat, title, elected/appointed/acting status where applicable, effective dates when documented, first/last observed dates, state, and evidence. |
| `org_relationships` | Source and target office/body, relationship type, effective dates, and evidence. Use separate types for reports to, appointed by, governed by, and provides staff support to. |
| `contact_methods` | Person or office owner, work phone/extension, work email or contact-form URL, direct/shared designation, evidence, and verification dates. Keep the published value and normalized search value. |
| `directory_observations`, `directory_reviews` | Source snapshot, fetch result, exact field and locator, parser version, candidate value and reviewer decision. Preserve historical claims even when a newer value is selected. |
| `directory_record_links` | Typed relationship to an agenda item, body, issue portfolio or legislative office. Record the reason for the link and the evidence that supports it. |

Match on official provider ID first. With no ID, use a scoped comparison of agency, identity and role, or a uniquely identified official contact. Name alone and a shared inbox or office number are insufficient for merging two people. Stage uncertain matches for review. Preserve original title and office wording alongside normalized search labels. Keep contact, assignment and evidence changes atomic in SQLite, and keep source payloads available for replay.

## Display the directory

Add a Government Directory view within the existing Policy Trackr Streamlit navigation. Search by name, position, jurisdiction, district, department, body and documented issue portfolio. Provide three entry points into the same records.

- **Elected official or seat.** Show the current officeholder, effective term, direct staff, shared board or council support, the published work contact for each, and previous officeholders.
- **Department or agency.** Show its head, deputies, listed staff, main line or inbox, and the sourced chain of oversight. Provide a link to the Board, city council, or executive office that appoints, supervises or governs it.
- **Agenda item or issue.** Show the staff contact named on the item and the responsible office. On issue pages, show evidence for listed contacts, such as an agenda item assignment or a published policy portfolio.

Display the selected source, verification date and coverage state. If a direct contact is unknown, show the office line, inbox or form. Tell users whether an office is fully inventoried, missing named staff, awaiting review, or using an older verified snapshot. Keep assignment history available from the same record.

## Update, reconcile and recover

1. **Schedule refresh jobs.** Start with a weekly scan for elected-office and council pages, a monthly scan for stable directories and organization charts, and an event-triggered check after a published appointment, swearing-in, or council reorganization. Make timing per source. Include Refresh now, Retry, and Upload actions in the directory admin view.
2. **Compare successful snapshots.** Record each attempt. Use the last complete snapshot for comparison. A changed work phone can be proposed or applied from the source that owns that fact. A changed officeholder or reporting line needs a dated official record or administrative review. Confirmed replacements close the previous assignment and create a new one. Use observation dates when actual effective dates are unknown.
3. **Keep facts visible through outages.** A failed request, layout change, partial directory or missing name does not end an assignment. Keep the last verified record, show the source status, retry, and queue unresolved removals. An unchanged successful snapshot advances the verification date. Keep conflicts visible to reviewers and choose the primary record using field-specific source authority.
4. **Review in context.** Show prior and proposed values, snapshots and locators side by side. Allow accept, reject, correct, link, or mark vacant. Record the actor and reason. An automatic rerun respects reviewed decisions. A subsequent conflicting official observation returns to review. Scope jobs to office or source, deduplicate overlapping refreshes, and apply bounded retry.

## Implementation slices and gates

| Slice | Demonstrate before merging |
| --- | --- |
| **1. County inventory and shared schema** | All five Board district offices and the Clerk exist with evidenced office contacts or visible gaps. Import one district staff roster and one agency leadership source. A person can appear in multiple assignments without duplicate person records. County governance edges distinguish supervision, appointment, and board oversight. |
| **2. City fixtures and Policy Trackr view** | Import saved Santa Rosa and Windsor directory fixtures. Show one elected official's assigned staff or shared council support, a department with a shared contact, and a clerk who supports council while reporting through management. Replaying a fixture creates zero duplicate people or assignments. |
| **3. Scheduled maintenance and evidence links** | A successful refresh updates verification metadata, a failed fetch preserves the prior view, a documented personnel transition retains both assignments, and manual upload is replay-safe. An agenda contact opens its source item and cannot silently establish a standing assignment. |
| **4. Coverage expansion** | Track all nine municipalities by expected office. Each has a current council roster and at least one verified contact route for its council, clerk and management offices, or an explicit missing state. County agencies and elected offices receive the same coverage accounting. Import one existing Sacramento workbook through the read-only staff adapter and compare its projected records against Policy Trackr's existing view. |

Build the first three slices without changes to the existing legislative staff import or quota paths. Add source adapter symbols, directory fields, jobs, and view entry points to the code atlas and dictionary as each slice merges.
