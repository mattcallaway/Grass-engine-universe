# Grass Engine Universe product blueprint

Grass Engine Universe is a research workspace for following California politics through public evidence, with the deepest coverage in Sonoma County. Start from an issue, person, office, public decision, or payment. Follow the trail across jurisdictions, see what has changed, open the original record, and learn what needs further research. See [the standalone implementation stages](STANDALONE_IMPLEMENTATION_STAGES.md) for the local pilot and [roadmap benchmarks](../../ROADMAP.md) for acceptance targets.

## The experience we want

Imagine opening a watch for housing and finding a California bill hearing, a Santa Rosa zoning item, a County vote, and a later public contract. The issue page establishes what each body could decide and what it actually did. One click opens the relevant bill version, agenda item, minutes passage, or contract. The same page shows related campaign spending when a filing supports the link. Entries with missing minutes, stale filing coverage, or disputed identity are visible with their current status.

The researcher can save the issue, ask what changed since the last review, build a source packet for a colleague, and assign follow-up on a missing vote or filing. A second researcher can resume the work from the packet and its citations.

| Surface | Job it does |
|---|---|
| Watch desk | Show upcoming hearings and deadlines, new documents, changed records, amendments, and withdrawn items across saved watches. Group multiple changes to the same occurrence while preserving its history. |
| Issue workspace | Show a dated timeline from proposal through decision and implementation. Include a view of relevant jurisdictions, responsible bodies and explicitly sourced crossovers. |
| People and offices | Distinguish a person from the seat they hold and show terms, vacancies, authority, recorded votes, bills, documented positions, and finance links. |
| Finance and influence | Compare candidate-controlled receipts, outside spending, lobbying disclosures where available, and public contracts in their own categories. Make every displayed total reproducible. |
| Evidence and review | Show the exact source version and original wording. Let a reviewer correct a match, check a contested claim, or assign research when a source is missing. |
| Search and handoff | Search known names, aliases, committee IDs, measures, phrases and dates. Export the evidence and coverage that support a result, with a dated manifest for replay. |

## What we have and what Universe still needs

| Domain | Available foundation | Needed to make it work together |
|---|---|---|
| Legislation | Policy Trackr bill, session and roll-call logic, civic topic rules, and the tested `bee0e1f` register prototype and fixtures | A Universe-owned read-only snapshot adapter, typed lifecycle and vote records, a scoped freshness manifest, and session-accurate crossover resolution |
| County and municipal decisions | Manual County file `2026-0337` prototype; agenda, packet and HTML examples; labeled extraction fixtures and published source plans | Meeting and occurrence identity, verified agendas/minutes/outcomes, separate vote coverage, revision tracking, a review queue, and source-specific acquisition checks |
| People and institutions | A government directory plan and initial sources for County, cities and Sacramento | Versioned jurisdictions, offices, terms, governing bodies and seats. Resolution rules that preserve ambiguous identities, historical appointments and body authority. |
| Campaign finance | Sonoma Reader, source-backed ledgers, reviewed counting treatments, filing recovery records and the pinned SMART control | A narrow versioned export and reconciliation test first. Expand to local clerk and state sources with per-source coverage, amendment handling, overlap review and an explanation of every total. |
| Influence and implementation | Political research archive, public records and PRA collections, influence workbook snapshots, and a separate PRA adapter source kit | Reviewed links to contracts, public positions, organizations and hearings. Separate contact, support, spending and award relationships. Maintain dates and exact evidence for each. |
| Local classification | Municipal seed cases, phrase rules and a local model feedback plan | A fixture runner, item/span validation, model/config versioning, reviewed examples, an abstention workflow and a held-out evaluation. |
| Application and operations | Universe roadmap, function map, crosswalk and regression reference points. Policy Trackr is a separate working application. | Universe-owned app, schema, staged publication, indexers, review UI, job store, access controls, and tested backup, restore and rollback. |

## How the pieces fit

```mermaid
flowchart LR
    A["Source adapters"] --> B["Versioned evidence"]
    B --> C["Typed records and claims"]
    C --> D["Review and publication"]
    D --> E["Search, timelines and watches"]
```

### Stable identities connect the domains

- **Place and authority.** Store jurisdiction, body, geographic scope, and the office or role with authority. A City Council vote, a state committee action, and a County implementation step can address the same issue while retaining separate identities.
- **Policy and actions.** A bill belongs to a legislative session. A local matter can return to several meetings. One meeting can contain proposals, motions, votes, and decisions. Distinguish posting, hearing, adoption, effective, and observed dates. Store reversals and amendments as new events.
- **People and organizations.** Separate people, offices, terms, government bodies, organizations, and campaign committees. Connect provider-specific IDs only when evidence supports the match. Shared names and addresses can generate candidates for review.
- **Finance.** Keep filing versions and schedules separate from underlying transactions and reviewed counting treatments. Use integer cents. Preserve the source and recipient roles so candidate-controlled activity, outside spending, and public expenditures remain separately queryable.
- **Issues.** An issue is a reviewed research topic with terms, exclusions, jurisdiction and time scope, and links to relevant records. Shared membership supports discovery. An explicit crossover or influence claim requires a separate link with its own evidence.

### Evidence is the common contract

Every adapter supplies a source namespace, native identity, coverage window, original artifact or source reference, version or digest, and retrieval status. Keep the original and the exact locator. An agenda assertion can cite one item. A recorded outcome can cite minutes at another locator. Both may occur in the same artifact.

Universe normalizes incoming records, stages them, and validates the batch before publication. Keep missing, stale, partial, and disputed states queryable. A failed refresh preserves the previous published selection. A re-run does not duplicate events or money, and a later correction can be published as a new version while older citations remain open.

Each relationship identifies what was documented. Examples include sponsored a bill, voted on a motion, received a disclosed contribution, reported independent spending in support, received a public contract, and explicitly cited another policy. Similar timing, shared names, or a classifier's topical match can produce a research lead. Human review and a qualifying source are required to confirm a connection. The app can surface questions about influence while preserving the distinction between a recorded link and a causal explanation.

### One set of records powers different views

Make the Universe register the authoritative store for approved actions, assertions and links. Use derived indexes to power text and faceted search, timelines, profiles, large lists and dashboards. Rebuild those indexes from the published records. Start with the scoped SQLite register from the approved implementation plan. Evaluate a different database or search service once measurements show a concrete concurrency, search, or deployment requirement.

Keep adapters at the boundary. Policy Trackr owns its live data, accounts and jobs. Sonoma Reader owns finance assembly and accounting. Universe owns its target schema, review, publication, user experience and integration tests. Keep new ingestion jobs in Universe so they can retry, deduplicate, and fail with visible coverage. Maintain the [integration function map](INTEGRATION_FUNCTION_MAP.md) and [symbol crosswalk](INTEGRATION_FUNCTION_CROSSWALK.tsv) as ports and adapters become real.

For models, use a bounded item packet and versioned evidence spans. A local model can suggest topics, extract candidate facts, and help draft summaries. Keep researcher decisions and corrections auditable. Reuse approved examples, test against unseen cases, and require a qualified source and review for named votes, verified money, and confirmed crossovers.

## Grow by adding complete paths

1. **Prove one issue locally.** Read state and federal legislative fixtures, stage and verify publication, then add the real County file `2026-0337`. Open the proposal and recorded action, distinguish missing vote coverage, and test replay and restore.
2. **Give staff a reason to return during a meeting cycle.** Qualify County and Santa Rosa sources, detect changed packets and decisions, and deliver a small watch list. Keep classification and evidence review available when acquisition fails. Measure coverage per body and source family.
3. **Put people and jurisdictions on the timeline.** Add verified office terms and legislative assignments, then expand to Sonoma's other cities, agencies and districts. Show appointment and vacancy dates and preserve uncertainty.
4. **Add finance and implementation.** Run the SMART Measure B reconciliation before showing reviewed totals. Add campaign committee relationships and scoped contract or implementation records next. Verify each domain from its own source and show limitations beside the result.
5. **Expand the California layer and research tools.** Broaden state legislative, committee, policymaker and finance coverage by proven adapter. Follow state-to-local implementation and add jurisdiction comparisons, public evidence packs, and research handoffs. Keep federal records available when they help explain the California or Sonoma action.

Measure success by whether a researcher can answer a question, open decisive evidence, understand why records are linked, identify the coverage gap, and see what changed. Track time to source, coverage by source and date range, wrong identity joins, alert usefulness, citation resolution after restore, and reconciliation differences in cents.

The strategic choices in this blueprint are proposed product and architecture decisions. The current build plan and acceptance gates remain in the standalone implementation stages.
