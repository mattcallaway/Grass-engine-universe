# Grass Engine Universe
## Elected officials, public decisions and campaign support

**Start with a sourced roster of elected offices and officeholders. Use it to connect existing finance and legislative records, then put the joined information in one dashboard.** A person can hold several offices, run more than once and be associated with multiple committees. Give each person one profile, with separate dated terms, campaigns and official actions. That lets a researcher see what someone did in office and what the public record shows about their campaign support.

## What we have and what we need

| Workstream | On hand | Merge or adapt | Build or source |
|---|---|---|---|
| Elected-official directory | Sonoma Reader candidate, entity and certified election records. LegiScan people in the inspected scanner. | Link known people to their candidacies, committees and legislative identifiers. | A complete inventory of seats within scope, current occupants, past terms, vacancies, interim appointments, source citations and last-verification dates. |
| Campaign finance | Sonoma Reader SQLite. Committee, filing, money, independent spending, review and coverage structures. The supplied database reproduced its HTML byte for byte. | Import reviewed records and link them to campaigns and committees. Preserve report windows, amendments, outside spending, counting treatment and source pages. | Coverage checks by official, campaign and reporting period. Collect missing city and county filings. Add state and federal finance sources when needed. |
| Legislative decisions | The inspected Policy Trackr source has bills, texts, people, roll calls and legislator votes. The latest version is pending. | Bring in public bill actions, sponsorships and individual recorded votes with provider IDs and citations. | Confirm which sessions, bills and roll calls are actually populated in the latest corpus. Track coverage and refresh. |
| Local decisions | Official calendars and document portals for the county and cities, with a source registry from discovery. Prior WordPress RSS/ICS work is a reference for meeting discovery. | Reuse official source links and evaluate the old calendar importer if available. | The agenda and minutes engine. Archive document versions, link agenda items to motions and outcomes, and attribute votes where the minutes name voters. Start with a manual review lane. |
| Supporters | Sonoma finance records and prior endorsement research are possible inputs. | Keep contributions, public endorsements, independent expenditures and positions on specific policies separate. Preserve the target and date for each relationship. | Source and editorial coverage for endorsements, testimony and organization positions. Record retractions and changing positions with dates. |
| Dashboard | Sonoma Reader and Policy Trackr have separate interfaces and source material. | Bring together public, source-linked records through read-only imports. Keep their source-specific rules. | Shared search, official profiles, issue views, decision history, campaign finance views, evidence and coverage. Host on your VPS. |
| Ongoing jobs | Owner has a local model available. | Use it for suggested topic tags, matching candidates, changes between document versions and draft summaries. | A scheduler, review queue, job history, retries, and quality checks. Validate model output against cited passages. |

## Define the universe of elected seats

Use **public office that serves all or part of Sonoma County** as the geographic rule. Record office, governing body, jurisdiction, district, term and status. Keep candidates and past officials searchable, and label who is currently serving separately from winners awaiting the start of a term. An appointment into an elected seat belongs in the term history with a distinct accession method. For bodies with a mix of elected and appointed seats, record how each seat is filled.

| Roster release | Seats covered | Authoritative inputs |
|---|---|---|
| First roster | County supervisors and countywide elected offices. City and town councils and directly elected municipal offices across all nine municipalities. State and federal legislators whose districts serve Sonoma County. | Official government body rosters, clerk records, certified results, appointment or swearing-in records when relevant, and official legislative directories. |
| Complete local expansion | Elected school and community college trustees and elected special-district directors serving the county. | Education and special-district inventories for the list of bodies, then each governing board's roster, clerk records and election records to verify seats and occupants. |
| Optional context | Statewide offices and appointed regional bodies relevant to a particular issue. | Official rosters and appointment records. Keep these role types explicit. |

Use the [Sonoma County Elections Database](https://electionstats.sonomacounty.ca.gov/) for election history, then verify service against official rosters and dated records. Use [California's representative lookup](https://findyourrep.legislature.ca.gov/) and the [U.S. House lookup](https://www.house.gov/representatives/find-your-representative), alongside official body pages, for representation. Use the [Sonoma County Office of Education directory](https://www.scoe.org/directory/school-districts-and-schools) to enumerate school districts.

Keep a published denominator for each roster release. Every verified seat gets an occupant, vacancy or needs-verification state. Show how many seats and officials have checked terms, finance coverage and decision coverage. Roster completeness is its own measure.

## Link the records that belong together

| Record | Link and check |
|---|---|
| Officeholder term | Person → seat and body → start and end dates → elected or appointed → source. This establishes who could act on a particular day. |
| Campaign | Person → office sought and election → associated candidate-controlled committee IDs and applicable filing authorities. Confirm the mapping by office and cycle even when a committee ID recurs. |
| Outside support or opposition | Independent committee → reported action → named candidate or measure and position → filing date and source. Show these amounts separately from campaign-controlled receipts and expenditures. |
| Legislative action | Person → recorded sponsorship or vote → bill, session, version and roll call. Apply the correct role at the time. |
| Local action | Agenda item → motion or decision → governing body → adopted record or minutes → individual votes where recorded. A meeting outcome can be known even when individual votes are unavailable. |
| Public position | Person or organization → dated endorsement, testimony or statement → candidate, policy or decision → dated evidence. |

Use internal IDs with audited links back to source IDs. For ambiguous names, compare office, dates, jurisdiction and authoritative IDs, then review. Keep a clear way to correct a match. Public records should retain a stable filing, page, item or roll-call reference even as the dashboard changes.

For missing finance, follow the filing authority. [California's local filing guidance](https://www.sos.ca.gov/campaign-lobbying/cal-access-resources/cal-access-users-manual/campaign-finance-faq-table-contents-section-1/cal-access-faqs-s1-q11) points researchers to the applicable city or county clerk, [California Power Search](https://powersearch.sos.ca.gov/index.php) is a state-level research starting point, and the [FEC](https://www.fec.gov/data/) provides federal finance data. A gap in the Reader becomes explicit collection work. The [LegiScan manual](https://api.legiscan.com/dl/LegiScan_API_User_Manual.pdf#page=7) identifies person and roll-call feeds. The latest scanner inspection will determine what can be reused directly.

## The dashboard

- **Home.** Upcoming decisions, newly recorded votes, revised agendas and filings, and the issues you follow. Include a coverage indicator.
- **Officials.** Search by body, office, jurisdiction and term. An official's page shows service history, legislative and local actions, campaign committees, receipts and spending by period, independent support or opposition, and sourced endorsements.
- **Issues and decisions.** A timeline of versions, hearings, motions, votes and next public opportunities. Filter by government body, issue and action type.
- **Campaign finance.** Follow committees, donors and spending to filings. Compare comparable reporting periods and see which records are incomplete.
- **Sources and coverage.** Open the exact record behind a row. See stale sources, partial imports, unverified identities and outstanding source requests.

These views use one shared catalog and evidence store. Public records are brought in through adapters even if the source applications keep their own databases and workflows. A simple relational model and full-text search are a reasonable starting point. Your VPS hosts the dashboard, evidence and scheduled ingestion. The local model operates on bounded public evidence and can propose labels and links for review.

## Delivery order

| Stage | Deliverable | Ready when |
|---|---|---|
| 1. Roster and gap audit | Seat inventory, sourced officeholder terms and worklist. Compare eligible records against Sonoma Reader and the available scanner. | Each pilot seat has a sourced occupant, vacancy or verification task. Each city and body can be tracked toward full roster coverage. |
| 2. First complete official profiles | Pilot a supervisor, a Santa Rosa councilmember and a state legislator serving Sonoma County. Link finance data where available, one verified public decision per applicable source, and source coverage on every profile. | A researcher can open the originals, verify a term and a recorded decision, and reproduce one scoped finance total. |
| 3. Dashboard and local decisions | Release joined search and profiles. Add a two-source agenda/minutes pilot with [Sonoma County Legistar](https://sonoma-county.legistar.com/Calendar.aspx) and [Santa Rosa Legistar](https://santa-rosa.legistar.com/Calendar.aspx). Allow manually sourced decisions while automation improves. | A revised agenda links to approved minutes and a motion. The interface distinguishes an agenda proposal, a body decision, and an individual recorded vote. |
| 4. Expand coverage | Finish the first roster, then widen local sources by body. Fill gaps in city finance, verify state and federal finance adapters, and add school and special-district seats. | Coverage reports reflect actual source support and define any limits by body, period and record type. |
| 5. Explore advanced ideas | Cross-jurisdiction policy comparisons, long-term commitment tracking from vote to delivery, citation-backed Q&A, and timelines that highlight when published claims change. | Teams are already using the roster, profiles and sourced records to answer recurring questions. |

**The first concrete deliverable is the roster and coverage audit.** It should list the seat, current or incoming holder, term dates, official source, Sonoma Reader matches, LegiScan identifiers where applicable, local meeting source, and next missing record. That turns “how much do we have?” into a checkable inventory. It can start while you’re obtaining the newest scanner.

The roster tiers, pilot profiles and storage approach are planning recommendations. The current discovery verifies the supplied Sonoma Reader and the previously inspected scanner source. The latest scanner's data coverage, complete roster counts, and live municipal extraction remain to be verified. This is a planning document. Priority precinct or voter-file integration is outside this phase.
