# Standalone Grass Engine Universe implementation stages

## Product and source ownership

Grass Engine Universe owns the application, issue register, evidence store, classification review, and integration adapters in this repository. Policy Trackr continues to own its application, bill cache, jobs, accounts, quota, and releases. Reuse selected code and tests from its `bee0e1f` pilot through explicitly reviewed ports. Treat formulae, identifiers, fields, and status conventions from each outside system as source contracts. Start from [Roadmap and benchmarks](../../ROADMAP.md) for product acceptance.

| Source | Initial input and boundary |
|---|---|
| Policy Trackr pilot | The exact candidate `bee0e1f` is a porting and regression reference. Begin with local copies and state/federal fixtures. Keep the source corpus read-only and port only the parts needed by the pilot. |
| Official municipal records | Begin with the Sonoma County file `2026-0337` proposal and final meeting evidence used by the existing fixture. Use additional labeled PDFs and HTML to qualify extraction and classification later. |
| Sonoma Reader | Import a narrow, pinned, reviewed export with scope, period, treatment and provenance. Use the SMART Measure B control to verify totals. |

The [integration function map](INTEGRATION_FUNCTION_MAP.md) and [symbol crosswalk](INTEGRATION_FUNCTION_CROSSWALK.tsv) identify the upstream code and proposed Universe contracts for these stages.

## Stage 1. Establish the register foundation

**Scope includes GE-001 and GE-006.** Work from Universe `main` at `8ca3168` plus the verified Policy Trackr pilot tree. Start with one Universe-owned SQLite register and an independent local entry point for initialization, ingestion, verification, and reading. A UI framework and hosted topology can be decided separately.

1. Inventory the pilot module, tests, County fixture, and restore verification hook. Record the source revision and match each reused behavior to a Universe test or an intentional adaptation.
2. Define stable source, occurrence, evidence and action identities. Keep raw source values and locators. Store observations by version and keep issue membership independent of source crossovers.
3. Port the minimum read-only legislative projection and staged publication workflow. Add Package A so the selected action/version set equals the declared batch in both directions. Verify inherited selections through an explicit legacy path. Verify inside the publication transaction and during restore.
4. Carry forward the pilot regressions that apply to the port. Add fixtures for a valid but wrong selected version, a missing member, an extra member, an interrupted publish, an identical replay, and older citation lookup after restore.

**Exit evidence** consists of a local test that proves deterministic replay, rollback, and rejection of every mismatched selection. Verify that the original legislative fixture is byte-identical and that the workflow makes zero live LegiScan calls.

## Stage 2. Ship the manual County pilot

**Scope includes GE-001, GE-006, and GE-031.** Stage 1 is the dependency. Keep one manually entered County issue as the demo.

1. Add Package B with distinct coverage for proposal, decision, and named votes. Scope a citation to the artifact version, locator, and role. Allow one artifact to support different claims at distinct locators. Track missing or disputed claims independently from whether a source batch was imported.
2. Import and review file `2026-0337`. Show the proposal and recorded action separately, open the original supporting evidence, and show unavailable named votes as a separate coverage gap where applicable.
3. Show the published County item alongside one California and one federal example. Verify that the local item is searchable and can be watched without a bill crossover. If the demo includes a crossover, require an exact sourced clause and verify session disambiguation against fixture data.

**Exit evidence** shows the reviewer can import, review, publish, search, open citations, and reopen a historical citation in a disposable Universe instance. A draft, replay, or disputed replacement cannot silently displace the last verified publication.

## Stage 3. Qualify classification and scheduled intake

Use the manual workflow to label representative items and link each suggested claim to an exact source span. Compare phrase rules, a local model, and a local model with approved-example retrieval against the same fixture set. Keep reviewed classifications stable across reruns. Add a Universe municipal job store only after the local intake and retry behavior are verified.

**Exit evidence** shows that County and Santa Rosa source routes each report available and missing coverage separately. A failed fetch preserves the last good view and explains the gap. An amended packet retains its predecessor. Automatic named-vote publication is gated on evidence for the specific body and motion.

## Stage 4. Add one reconciled Sonoma finance export

Use a reviewed export from the pinned Reader database `0b18d2a4…`. Reproduce the three-period SMART Measure B control of $221,975 itemized plus $1,125 unitemized, or $223,100 on that defined basis. Label the recorded original Schedule A verification gap. Preserve version, scope, amendments, duplicate decisions, and source links. Start schema and fixture preparation alongside earlier work where it does not depend on the issue register.

**Exit evidence** includes replaying the same export without duplicating counted rows. A reviewer can trace the amount to its basis and supporting evidence. A reconciliation failure is visible as a coverage or review issue.

## Record results at each stage

Record the Universe commit, upstream reference, fixture identity, exact test command, result, open gaps, and whether the test ran against a local fixture or an official source. Current evidence comprises a verified Policy Trackr pilot and roadmap review. Universe implementation and deployment remain pending. The government directory and broader coverage release follow the first verified issue-register pilot. Host deployment requires a separate decision after the local acceptance checks.
