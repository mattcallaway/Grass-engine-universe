# Grass Engine Universe roadmap

**Planned.** The first build ships a shared issue register in Policy Trackr. Federal, state and local actions qualify independently, and sourced crossovers add context. The first release connects a sourced roster of elected officials to public decisions, campaign finance and documented support in one dashboard. This roadmap defines proposed acceptance targets. The team will record actual results at each checkpoint before calling it complete.

Start with Sonoma County, its nine municipalities, and state and federal legislators serving the county. Add elected education and special-district boards after the first release. Priority precinct analysis and voter-file integration are outside this phase.

See the [expanded product plan](docs/roadmaps/Grass_Engine_Expanded_Product_Plan.md) and [LegiScan integration design](docs/roadmaps/Grass_Engine_LegiScan_Ingestion_and_Classification_Design.md). Use the [latest LegiScan techmap and audit](https://github.com/mattcallaway/legiscan_private/tree/fcd557aac69150ccd270e3fc463118d688945028/docs/techmap) to map existing functions, UI paths, worker jobs and classification before changing code. The checked repo revision is `fcd557a`. The audit describes `95d5f75`. The VPS deployment is unverified. See the [Sonoma County and Santa Rosa ingestion specification](docs/roadmaps/Grass_Engine_Sonoma_and_Santa_Rosa_Calendar_Ingestion_Spec.md) for observed calendar and vote routes, and the [municipal fallback and universal intake plan](docs/roadmaps/Grass_Engine_Municipal_Source_Fallback_and_Universal_Intake.md) for coverage and recovery.

## Checkpoints and benchmarks

| Status | Checkpoint | Deliverable | Benchmark to advance |
|---|---|---|---|
| [ ] | 1. First-build issue register | A shared register, cached California and federal actions, manually sourced municipal items, and a local item adapter into Topic Inbox and Civic Tags. | In one CEQA-themed fixture, find a federal action, a state action and a local decision, with the right authority, type, status and original evidence. Confirm a standalone local action appears in search, classification and a watch without a bill link. Confirm a documented crossover resolves to the correct bill session and source clause. Verify zero LegiScan API calls for reads and municipal work. |
| [ ] | 2a. Municipal discovery and evidence | Cron scans County and Santa Rosa calendars and meeting-detail pages. The existing worker acquires documents. Published feeds and manual intake cover gaps. | Verify the exact calendar, issued document and vote-page routes from the VPS. Replaying discovery creates no duplicates. Retain both versions of a changed packet at the same URL, flag a cancellation, and link approved minutes to their item and outcome. Target 95% meeting discovery per body over four weeks. Report document and vote coverage separately. |
| [ ] | 2b. Named vote capture by body | Extract source-backed named votes from finalized action history or approved minutes. Preserve consent-vote scope, motion, person, vote wording and citation. | Build a mixed set of 20–30 official examples with counts by body and hold back some examples for verification. Include consent votes, split votes, recusal or absence where available, amended motions, draft minutes and outcomes without a roll call. Every automatically published named vote in the review set must match the official person, vote and motion and resolve to its exact source. Report successful retrieval and verified-vote coverage against the examples where names are officially available. Keep automatic named vote publication disabled for a body whose retrieval or attribution remains unreliable. Show known outcomes and the vote coverage gap independently. |
| [ ] | 2c. Visible failures and recovery | Status on the affected field, record or source and date range. From the record offer retry, official link or pasted excerpt, source-backed manual entry, and manual file upload. | Simulate a blocked vote page, a failed calendar scan, and incomplete extraction. On a blocked vote page, retain the known outcome, explicitly show individual votes as unavailable and give the user a recovery action. On a failed scan, preserve the last good record and mark coverage stale. Verify that both manual entry and upload can resolve a gap with cited evidence, provenance and review history. Surface a conflicting later source for review. |
| [ ] | 2d. Automatic classification with manual fallback | Apply the existing Topic Inbox and Civic Tags to acquired, uploaded and manually entered records. Allow manual correction or classification, with an explicit pending or unclassified state. | Verify that uploads and manual entries enter the classification queue. Simulate a classifier failure and confirm evidence stays searchable and a reviewer can classify it manually. Retry automatically and confirm it preserves the manual decision. Keep sourced vote extraction separate from issue classification. |
| [ ] | 3. Roster and coverage baseline | A seat inventory, sourced officeholder terms and a record-by-record gap list. Start this in parallel. | Cross-check 100% of governing bodies in scope against official rosters. Give each seat a source and occupant, vacancy, incoming or needs-verification status. Report verified coverage separately. |
| [ ] | 4. Source reconciliation and three profiles | Reviewed Sonoma Reader export, public legislative mappings, and profiles for a county supervisor, Santa Rosa councilmember and state legislator. | Spot-check 10 available legislative records. Reconcile one campaign reporting period to the cent, including an amendment and an outside expenditure case. Link verified terms, sourced decisions and coverage to the three profiles. |
| [ ] | 5. VPS dashboard pilot | Unified search, issue register, official profiles, finance, citations and coverage. Evaluate the existing audit findings that affect the chosen UI and worker paths. | Two reviewers complete the five tasks below. Restore a backup to a test environment and resolve sample citations. Test that a municipal job request can be retried without duplicating records. |
| [ ] | 6. First coverage release | Finish first-roster verification and expand municipal coverage in batches. | Publish separate coverage by body and period. Demonstrate that more than one calendar-page family can handle archives, amendments, and cited decisions before broad rollout. |
| [ ] | Optional. Local model evaluation | Evaluate model assistance for topic suggestions, revisions and cited drafts alongside existing rules. | Use at least 50 reviewed records, report precision, recall and abstentions, and verify citations. Search, manual intake and scheduled discovery continue during model downtime. |

The first-build gate includes checkpoint 1 and the municipal discovery, visible recovery and classification paths in 2a, 2c and 2d. Checkpoint 2b is the gate for enabling automatic named votes for each body. While a source is under test, the register can still show a documented outcome, make vote coverage explicit and accept source-backed manual corrections.

## Pilot tasks

- Open one issue across all three levels, filter to adopted local actions, and open one decision with no crossover link.
- Resolve a missing-vote or document gap by entering a cited record or uploading evidence, then review its suggested topic or classify it manually.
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
| Named vote capture and accuracy | Report automatic retrieval success on pages with published named votes. Separately report correctly attributed and cited member-vote entries divided by reviewed published entries, by body. Track unavailable fields, manual recovery and consent scope. |
| Failure visibility and recovery | For each tested failure type, verify a record-level or source-level indicator, a stated reason and at least one available recovery action. Report recovered gaps by manual entry, upload, retry or official link. |
| Classification completion | Track automatic suggestions, accepted classifications, manual completions and unresolved items, including for manually acquired records. |
| Citation accuracy | Sampled claims whose source opens and whose locator supports the displayed claim divided by all sampled claims. |
| Topic precision | Reviewer-confirmed suggestions divided by all emitted suggestions in the evaluation set. Track abstentions and missed topics separately. |

Append the actual date, owner, data revision, test window, numerator and denominator, benchmark result, evidence link and follow-up issue for each check. Mark a checkpoint complete after review. Use a documented exception when a source prevents meeting a target, and show the coverage limit in the product.

## Later work

Extend the roster and source audits to elected education and special-district boards. Explore cross-jurisdiction policy comparisons, vote-to-implementation history and cited research Q&A after the core dashboard has been used through a pilot meeting cycle.
