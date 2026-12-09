# Grass Engine Universe roadmap

**Planned.** The first release connects a sourced roster of elected officials to public decisions, campaign finance and documented support in one dashboard. This roadmap defines proposed acceptance targets. The team will record actual results at each checkpoint before calling it complete.

Start with Sonoma County, its nine municipalities, and state and federal legislators serving the county. Add elected education and special-district boards after the first release. Priority precinct analysis and voter-file integration are outside this phase.

See the [elected officials and dashboard plan](docs/roadmaps/ELECTED_OFFICIALS_AND_DASHBOARD.md) for what exists, what can be merged and what needs to be built.

## Checkpoints and benchmarks

| Status | Checkpoint | Deliverable | Benchmark to advance |
|---|---|---|---|
| [ ] | 1. Roster and coverage baseline | A seat inventory, sourced officeholder terms and a record-by-record gap list | Cross-check the published seat inventory against official rosters for 100% of bodies in the first roster. Each inventoried seat has a source and an explicit state such as serving, vacant, incoming or needs verification. Report the verified percentage separately. Review all unresolved matches before they appear on an official profile. |
| [ ] | 2. Establish what can be imported | Reviewed Sonoma Reader export, current scanner inspection and source mappings | Reconcile one campaign reporting period to the cent against approved Reader totals. Test one amended filing and one independent expenditure. When the latest scanner is available, record its revision and actual session and roll-call coverage. Spot-check at least 10 available legislative records against source IDs and published decisions. |
| [ ] | 3. Three joined profiles | One county supervisor, one Santa Rosa councilmember and one state legislator, with a manual path for sourced records | All three show an as-of date, evidence for the officeholder term, at least one sourced decision, and status for finance and decision coverage. Confirm one local outcome and one named legislative vote from their originals. Reconcile one displayed finance total. Resolve or visibly flag any ambiguous identity link. |
| [ ] | 4. Agenda and minutes pilot | County Board of Supervisors and Santa Rosa City Council ingestion with version history and a manual review queue | Compare output with both official calendars over four consecutive weeks. Target at least 95% meeting capture per body and count missed meetings explicitly. In fixtures, retain both copies of a revised agenda, flag a cancelled meeting, and link approved minutes to their item and outcome. Every attributed vote in a 20-record review sample must have a named source locator. If fewer than 20 are available, review all and report the denominator. |
| [ ] | 5. VPS dashboard pilot | Unified search, profiles, issues, decision history, campaign finance, evidence links and coverage | Two reviewers independently complete the three tasks below. All sampled published decision and finance claims have a usable source locator. Restore one backup to a temporary environment and confirm that sample profiles and evidence resolve. |
| [ ] | 6. First coverage release | Finish first-roster verification and widen municipal decision coverage in batches | Every first-roster seat is verified as serving, vacant or another documented official state, including incoming officeholders where applicable. Publish independent coverage percentages for finance and decisions by body and period. Confirm two portal families have passed the archive, amendment and evidence checks before broad municipal rollout. |
| [ ] | Optional. Local model evaluation | Topic suggestions, document changes and cited drafts | Compare against rules-only processing on at least 50 reviewed records spanning agendas, legislation and filings. Target at least 90% precision on emitted topic suggestions, report recall and abstentions by topic, and verify that every citation in the review sample resolves. Ingestion, search and review remain available during a model outage. |

Model evaluation can start after sample evidence is available. The dashboard and roster checkpoints can advance with manually sourced decisions while the latest scanner and municipal connectors are being verified.

## Pilot tasks

- Find who held a named office on a given date and open the confirming record.
- Find a recorded vote or motion on a named issue and open the exact vote record or minutes item.
- Find candidate-controlled receipts or spending for a stated period, distinguish independent spending, and trace the amount back to the supporting filing.

Record attempts, completion and time to source. Use the first trial as the baseline and aim for a median of under two minutes per task by the end of the pilot. If a task misses the target, record where people got stuck and run it again after the relevant change.

## Record results at each checkpoint

| Measure | How to count it |
|---|---|
| Verified roster coverage | Seats with current status supported by an official source divided by all inventoried seats in the stated scope. |
| Meeting capture | Unique meetings captured divided by meetings on the official calendar for the same body and observation window. Record cancelled meetings as published events with their status. |
| Finance coverage | Campaign-period pairs with reviewed filings divided by the pairs in the stated review scope. Show partial, missing and not-yet-reviewed counts. |
| Decision coverage | In-scope meetings or legislative periods reviewed for decision records divided by those expected in the stated scope. Track named vote availability as a separate count. |
| Citation accuracy | Sampled claims whose source opens and whose locator supports the displayed claim divided by all sampled claims. |
| Topic precision | Reviewer-confirmed suggestions divided by all emitted suggestions in the evaluation set. Track abstentions and missed topics separately. |

Append the actual date, owner, data revision, test window, numerator and denominator, benchmark result, evidence link and follow-up issue for each check. Mark a checkpoint complete after review. Use a documented exception when a source prevents meeting a target, and show the coverage limit in the product.

## Later work

Extend the roster and source audits to elected education and special-district boards. Explore cross-jurisdiction policy comparisons, vote-to-implementation history and cited research Q&A after the core dashboard has been used through a pilot meeting cycle.
