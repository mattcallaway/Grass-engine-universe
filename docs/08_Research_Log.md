# Research log

Discovery took place on December 9, 2026 Pacific time. Git checkouts and archival examination were read-only with separate working copies used for the Sonoma rebuild. No production deployment or repository write occurred.

| Workstream | Observed | Remaining |
|---|---|---|
| Parent repository | GitHub metadata and read-only clone indicate an empty public main. | Confirm what may eventually be published. |
| Three application repositories | Read-only cloned default branches. Compared snapshot comments against heads for the two supplied Git archives and generated file and symbol indexes. | CivicData synthetic mapped import and FTS check passed. Policy Trackr CLI smoke run encountered missing requests, and source inspection found a CLI import mismatch. Full desktop, Streamlit and GIS tests still need their dependencies and fixtures. Verify active deployment revision and scheduler independently. |
| Sonoma archive | ZIP root entries, scripts, SQL objects, embedded Reader metadata and selected docs inspected. SQLite integrity checks passed. Generator reproduced both HTML snapshots byte for byte. | Replay acquisition and workbook imports when original versions, rights and complete receipts are confirmed. Review individual factual claims against their primary records. |
| Municipal sources | Verified public indexes and publisher leads using municipal sites and provider calendars. Mapped all nine cities and County. | Live polling, endpoint coverage, archive depth, document bytes, rate limits and borough/body equivalents need fixture validation. |
| Petaluma | Official public participation document identifies meetings URL. A public aggregator shows recent examples. | Direct sampling and current canonical vendor IDs pending. |
| Cotati and Rohnert Park | Confirmed government landing surfaces. PrimeGov and historical Granicus/RSS respectively are leads. | Confirm current endpoints and migration boundaries with known meetings. |
| Policy Trackr host | Owner-supplied URL was checked via web retrieval without a usable production response for app verification. | Confirm deployed revision, service launch and corpus status with owner access. |
| Legacy WordPress meeting importer | Historical system context identifies RSS/ICS coverage and fallback behavior. | Obtain source and actual configuration before code reuse. |
| Model | Owner confirmed availability and intended use. | Placement, interface, privacy terms, performance and automation benchmarks. |

## Comparable products and reuse

| Product | What is worth comparing | What Grass Engine needs to test |
|---|---|---|
| [Plural Open](https://docs.openstates.org/) | Cross-state aggregation, API and bulk files | Can it supplement a particular LegiScan corpus gap with mapped authority IDs? |
| [OpenDisclosure and Oakland disclosures](https://www.oaklandca.gov/Government/Boards-Commissions/Public-Ethics-Commission/Disclosure-Information-and-Data) | Accessible campaign-finance disclosure search and presentation | Can a similar public view carry detailed source locators and show local clerk coverage gaps? |
| [DocumentCloud](https://documentcloud.github.io/help_center/help/api.html) | Primary document annotation, search and embedding | Explore optional publication integration for approved records. Keep a self-hosted evidence reference as the archival baseline. |
| [MuckRock](https://help.muckrock.com/API-19ef889269638147bbb7d8cc8af8e0fc) | Public records request workflow and API | Evaluate a link to official correspondence and a trackable internal request history. |
| [California Record Sonoma County](https://californiarecord.org/sonomacounty/faq) and [CivicMined Petaluma](https://petaluma.ca.civicmined.org/meetings) | Local meeting discovery and processing examples, especially where an official index is difficult to navigate | Compare packet revision and minutes timing with primary sites. Focus on the evidence trail across domains. |
| [Legistar Web API](https://webapi.legistar.com/) | Transferable public body, event and item model | Test actual tenant-specific fields and access. Retain portal fallbacks. |

Direct links for all ten local coverage entries are in the municipal registry. App revisions are in the atlas. The checksum file identifies the source artifacts. Upstream PPG reports and maps record their own documented history, dependencies, prior audits, testing and known assumptions. The generated inventory records the files present at the inspected head, independently of those narrative documents.
