# Grass Engine Universe

Grass Engine Universe is a proposed research workspace for following public decisions across legislation, local government, elections and campaign finance. Its first job is to help someone answer a question with a dated record, a citation and a clear account of what still needs checking. A local organization could follow an issue through a city agenda, a council vote, a state bill, an implementation contract and subsequent monitoring, with the original evidence available at each step.

**Planned first build.** Extend Policy Trackr with one searchable issue register for state, federal and local public actions. Start with the cached legislative corpus, manually acquired municipal records, and cron scans of official County and Santa Rosa calendar pages. Extend the existing classification engine and worker to local material. Independent actions remain searchable and followable. Documented crossovers get their own sourced links. [Roadmap and benchmarks](ROADMAP.md) · [Product and engineering plans](docs/roadmaps/README.md)

## What exists today

| Component | Verified baseline | First role in Grass Engine Universe |
|---|---|---|
| [Policy Trackr](https://github.com/mattcallaway/legiscan_private) | Streamlit tracker, LegiScan corpus, Topic Inbox and Civic Tags, quota controls and durable worker | Application base, cached legislative actions and classification |
| Sonoma Political Reader | SQLite, source and filing workflow, 72 embedded HTML collections and a source-linked research workbench | Finance evidence adapter and model for coverage tracking |
| [CivicData](https://github.com/mattcallaway/local_voter_file_app) | Python and pywebview desktop UI, mapped CSV import, local SQLite and full-text search | Outside the first release |
| [Priority Precinct Generator](https://github.com/mattcallaway/priority_precinct_generator_beta) | Streamlit, Statement of Votes handling, spatial overlays and diagnostics | Outside the first release |
| [Grass Engine Universe](https://github.com/mattcallaway/Grass-engine-universe) | Planning repository | Home for planning and eventually shared contracts and services |

The Sonoma snapshot illustrates the value of building around evidence. Its HTML has 5,431 Money rows, 2,584 Connections, a 305-row Race coverage collection and filing-specific evidence. These are collection counts with different grains. A single campaign payment can appear on several schedules or in multiple reporting versions. The shared platform should reuse Sonoma’s reviewed counting rules and make source coverage visible alongside every total.

## How the pieces fit

```mermaid
flowchart TD
  M["Official meeting sources"] --> W["VPS ingestion workers"]
  L["Policy Trackr public corpus"] --> W
  S["Reviewed Sonoma exports"] --> W
  W --> E["Versioned evidence store"]
  E --> Q["Classification queue"]
  Q --> A["Private local model"]
  A --> R["Research review"]
  E --> I["Issue workspace"]
  R --> I
```

The VPS hosts the workspace, scheduler, evidence store and public-data adapters. The model can run on the VPS or on your separate machine over a private connection. Searches and source ingestion continue during a model outage. CivicData and precinct workflows are outside the first release.

## Who uses it

- **Policy staff** follow a topic across state bills, council packets, meetings and implementation dates.
- **Researchers and journalists** trace a filed payment or documented relationship to the original page, check amendments and see gaps before drawing conclusions.
- **Community organizations** keep issue histories, monitor published deadlines and share source-backed research packets.
- **Residents** find the responsible public body, its posted documents and official participation instructions.

## Three workflows worth testing

1. **Leaf-blower policy in Healdsburg.** Open the issue workspace, find the agenda item and staff report, compare the revised packet with the first posting, and follow the vote to the adopted text. The workspace distinguishes the scheduled item, reported action and effective date.
2. **A consultant appears in multiple sources.** Compare a filed campaign expense with an award record or staff report. Review possible identity matches. Follow separate evidence trails for each record and preserve unresolved differences in names, dates and scope.
3. **An official takes office midterm.** Find the dated appointment or swearing-in record, distinguish it from the election and campaign cycle, and show which later decisions fall within that official’s term.

## Planning decisions

| Decision | Proposed starting point | Revisit when |
|---|---|---|
| Repository structure | Umbrella repository for docs, shared contracts, adapters and the eventual VPS services. Separate app repositories. | Two apps repeatedly need atomic shared releases. |
| Database and search | Relational records with full-text search, typed relationship tables and an evidence store. | A representative corpus shows an unmet search or graph traversal need. |
| AI | Structured suggestions and drafts from the local model, with provenance and review. | Benchmarks establish what can safely move from review to routine processing. |
| First jurisdiction coverage | Sonoma County Board of Supervisors and Santa Rosa. | Both pass revision, coverage and operational tests. Healdsburg and Windsor then exercise different providers. |
| First dashboard | Official profiles, decision history, campaign finance, issue timeline and source coverage. | Users have tested it on recurring work for a full meeting cycle. |

## What We Haven't Thought of Yet

- **A correction trail that travels with an export.** Give every cited result a stable link to a dated version. When an amended filing or revised agenda changes a report, show which exports and issue notes need another look.
- **Coverage as a searchable record.** A researcher can ask which clerk offices, years, schedules and meeting bodies have been checked and which source failed or has a pending request. Compare the age of gaps across jurisdictions.
- **A decision-to-delivery timeline.** Link authorization, budget, solicitation, contract award and progress reports. Each stage has its own source and status. This would let staff monitor commitments between major meetings.
- **Institutional memory that survives staffing changes.** An issue handoff can carry dated primary sources, prior search terms, decision history, dead ends and the next unanswered question.
- **A public-source health monitor.** Detect a portal returning an empty list, a stale calendar or shifted file URLs. Report a source failure explicitly so staff can distinguish it from a quiet week.
- **A reusable evidence packet.** Export an issue timeline with page citations, coverage notes and a manifest of authorized documents. Recipients can check the record even after a linked portal changes.
- **A review of terminology drift.** Record how officials and documents rename the same program over time. Keep the phrases as searchable synonyms with date ranges and source examples.

## Documentation

| Start here | Contents |
|---|---|
| [Code intelligence standing order](docs/CODE_INTELLIGENCE_STANDING_ORDER.md) | Required reference for code changes, technical indexes, and review handoffs |
| [2026-12-09 code discovery and integration map](docs/discovery/2026-12-09/00_README_and_Executive_Summary.md) | Dated evidence: revisions, caller/callee contracts, schema and ID crosswalk, build/reuse matrix, municipal build spec, staged plan, owner decisions and the [pre-installation checklist](docs/discovery/2026-12-09/08_Preinstall_Verification_Checklist.md) |
| [Roadmap and benchmarks](ROADMAP.md) | Planned checkpoints and how to measure them |
| [Elected officials and dashboard plan](docs/roadmaps/ELECTED_OFFICIALS_AND_DASHBOARD.md) | Current scope, available records and missing capabilities |
| [Current LegiScan audit and module atlas](https://github.com/mattcallaway/legiscan_private/tree/fcd557aac69150ccd270e3fc463118d688945028/docs/techmap) | Current implementation map and audited baseline |
| [Project inventory and technical atlas](docs/01_Application_Atlas.md) | Revisions, app profiles, normal entry points, dependencies and design limits |
| [Sonoma Reader](docs/02_Sonoma_Reader.md) | Snapshot, rebuild and accounting findings |
| [Municipal engine and source registry](docs/03_Municipal_Engine.md) | County and all nine cities, ingest lifecycle and fixture plan |
| [Integration, data model and product](docs/04_Integration_and_Product.md) | Architecture options, contracts, knowledge graph and interface |
| [VPS and local model](docs/05_VPS_and_Local_Model.md) | Hosting, scheduled work, runtime options and evaluation |
| [Governance and roadmap](docs/06_Governance_and_Roadmap.md) | Privacy, evidence, MVP options, sequence and open decisions |
| [Coding and research handoff](docs/07_Handoff.md) | Acceptance tests, build order and upkeep |
| [Research log](docs/08_Research_Log.md) | Sources, comparisons, findings and unresolved gaps |
| [Source inventory](docs/source_inventory.tsv), [Python index](docs/python_index.tsv), [SQLite atlas](docs/sonoma_sqlite_atlas.tsv), [Reader collections](docs/sonoma_reader_collections.tsv) | Searchable file, symbol and schema maps |

**Status.** Discovery covers three read-only Git checkouts and the supplied Sonoma archive. Source inspection and snapshot checks are distinguished from runtime or production verification. The linked reports cover the remaining validation work.
