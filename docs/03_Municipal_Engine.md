# Local government intelligence and source registry

Registry entries record a confirmed publisher page or a clearly marked lead. Feed polling and adapter conformance have yet to be tested. Start with governing bodies in this table, then add commissions and special districts such as SMART and Sonoma Water after confirming their own source ownership and publication cadence.

| Jurisdiction | Primary source | Documents and adapter notes |
|---|---|---|
| Sonoma County | [Board Legistar](https://sonoma-county.legistar.com/Calendar.aspx) | Calendar exposes details, agendas, minutes, addenda and video columns. Test event and item API coverage with the publisher page as fallback. |
| Santa Rosa | [Council records](https://www.srcity.org/1375/Council-Meeting-Agendas-Minutes-Videos), [Legistar](https://santa-rosa.legistar.com/Calendar.aspx) | City index and Legistar calendar. Compare full packets with item attachments and track body-specific dates. |
| Petaluma | [City meeting portal](https://cityofpetaluma.org/meetings/), [official document referring to portal](https://storage.googleapis.com/proudcity/petalumaca/2024/08/Petaluma_Final-CITIZEN-PARTICIPATION-PLAN-2024.pdf#page=4) | Official city document confirms the portal. Verify current provider, attachments and archive depth from a live sample. |
| Rohnert Park | [Council meeting portal](https://cityofrohnertpark.hosted.civiclive.com/cms/One.aspx?pageId=19410524&portalId=3037873), [Agenda Center](https://www.rpcity.ca.gov/AgendaCenter) | Council meeting page and separate municipal archive surface. Historical Granicus agenda RSS is a lead. Verify canonical source for each body and period. |
| Cotati | [Meeting information](https://cotaticity.gov/1553/City-Council-and-Commission-Meeting-Info), [Agenda Center](https://cotaticity.gov/AgendaCenter) | Public city indexes verified. PrimeGov tenant and archive split require live validation. |
| Healdsburg | [Council Agenda Center](https://healdsburg.gov/AgendaCenter/City-Council-7/) | Agenda, minutes and packet entries. Test special meetings, competing packet versions and archive navigation. |
| Sebastopol | [City calendar](https://www.cityofsebastopol.gov/your-government/city-meeting-calendar/), [current council meeting](https://www.cityofsebastopol.gov/current-city-council-meeting/) | Calendar and separately linked PDFs. Test revised agenda names, historical search and WordPress attachment IDs. |
| Windsor | [Town archive](https://www.townofwindsor.ca.gov/721/Agendas-Minutes-Videos), [Granicus](https://windsor-ca.granicus.com/ViewPublisher.php?view_id=6) | Agenda, minutes and video links. Test historical RSS and city fallback. Keep translations linked by document role and language. |
| Sonoma | [CivicWeb portal](https://sonomacity.civicweb.net/Portal/) | Official meetings, agendas and documents. Verify separate meeting and document IDs, subscriptions and historical coverage. |
| Cloverdale | [Council Agenda Center](https://www.cloverdale.net/agendacenter/city-council-1) | Agenda, minutes and media. Previous-version pages exist. Test older records, category filters and the historical RSS lead. |

## Record lifecycle

1. **Discover.** Source record defines owner, publisher, jurisdiction, body, adapter version, cadence, time zone, canonical URL, and intervals supported. Poll allowable official endpoints, cache metadata and retain HTTP status and last successful date. For a 200 with an unexpected empty result, quarantine the run and compare with the official page.
2. **Version.** Identify meetings by a publisher-scoped ID where available. Record scheduled and actual dates separately. Preserve date-only events, amendments, reschedules, cancellations and continuances. Preserve exact downloaded bytes, source URL, final URL, hash, retrieval timestamp and publisher timestamp where supplied.
3. **Extract.** Use provider JSON or structured HTML first, PDF text next, selected OCR where needed. Preserve page labels, displayed item identifiers and link positions. Apply separate roles for agenda, packet, staff report, attachment, draft minutes, approved minutes, resolution and ordinance. Large or malformed files enter quarantine for inspection.
4. **Relate.** Link the agenda item to later minutes and votes using identifiers, then evidence-backed matching for ambiguous cases. Keep scheduled business, proposed action, reported action and signed instrument distinct. Treat conflicting variants and missing minutes as review items.
5. **Classify and review.** Run rule tags first and send bounded public text to the model for remaining categories, summaries and candidate cross-links. Display excerpt and locator. Staff review anything that changes a decision, citation or research claim.
6. **Observe freshness.** Track last success, expected coverage, new revisions, parser yield, failures by stage and publication lag. Compare historical snapshots periodically. Preserve a manual intake lane for clerk-provided or offline materials.

## Pilot and fixture plan

For County and Santa Rosa, acquire one regular meeting with minutes, one revised agenda or addendum, one cancellation or date-only record, one link failure, one scanned attachment and one date-bound late-arriving minute set. Verify exact page locators, date interpretation and item counts against the official listing. Add Healdsburg or Windsor to validate a second publishing platform. Sample quarterly backfill intervals before declaring coverage.

Reuse the earlier WordPress calendar’s RSS/ICS experience where source is available. Its display-derived fallback URLs and legacy 2025 RSS identifiers are verification leads. The new engine needs stable identity, version control, document retention and source health beyond scheduling.

## Adjacent source lanes

- **Legislation.** Policy Trackr approved export and [LegiScan documentation](https://legiscan.com/documentation). [Plural Open](https://docs.openstates.org/) can be evaluated as a second state-legislation feed with its own ID and coverage rules.
- **Filing and election records.** Start from the Sonoma archive manifest, [Sonoma County NetFile landing](https://netfile.com/public/landing/SON/campaign), city clerk sites, [CA Secretary of State filing guidance](https://www.sos.ca.gov/campaign-lobbying/cal-access-resources/cal-access-users-manual/campaign-finance-faq-table-contents-section-1/cal-access-faqs-s1-q11) and [Sonoma Elections Database](https://electionstats.sonomacounty.ca.gov/). Test bulk exports and contested amendments. For certified totals, record the applicable canvass and publication date.
- **Geography.** Locate authoritative district and precinct vintages through [County Open Data](https://data.sonomacounty.ca.gov/) and applicable election authorities. Track archive, identifier, effective range and geometry provenance.
- **Procurement.** [County Supplier Portal](https://esupplier.sonomacounty.ca.gov/) lists procurement opportunities. Connect separately to award notices, executed contracts, board actions and disbursements as verified sources become available.
