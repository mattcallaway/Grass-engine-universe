# Future coding and research handoff

This discovery document records earlier options. See the [current roadmap](../ROADMAP.md) for first-release scope and checkpoint order.

## Before implementation

Read the README, application atlas, Sonoma analysis, municipal registry and VPS/model design. Confirm the parent repository and selected source revisions before opening a change. Use the revision links in the [application atlas](01_Application_Atlas.md) to find original maps, setup docs and audit notes. Treat a claim in a historical audit as a search lead and confirm its code location in the current revision. Use the source and symbol indexes to locate entry points, then inspect adapters and calling paths.

Development has yet to be authorized. Prepare a private working tree and fixtures when coding starts. Confirm what output can be public because the parent repository is public. The documentation bundle is for user review.

## Smallest end-to-end implementation

1. Document authoritative source and dataset boundaries. Implement a frozen fixture representing one County or Santa Rosa meeting, its first agenda, a revision, one item, linked approved minutes and a public legislative or finance record.
2. Implement source runs and canonical documents, version history and exact evidence locators. Store and expose scope before adding search. Build a minimal issue timeline and document drawer.
3. Add live metadata retrieval for the two Legistar sources. Incrementally retrieve official documents and create diagnostics. Add a small sample Sonoma export through reviewed views and a public bill export through Policy Trackr.
4. Add model classification as a separate leased job using the adapter in the VPS design. Label output as draft. Degrade cleanly when the model host is unavailable.
5. Conduct a staff review with an issue timeline, one corrected record and the expected queue health between scheduled runs.

## Acceptance tests tied to use

| Scenario | Verify |
|---|---|
| Same fixture is imported twice | Stable source, document and event identities, unchanged counts, same accepted evidence |
| An agenda is silently replaced at the same URL | Prior bytes and citations remain valid, revision appears, changed areas reach review |
| A meeting is moved or cancelled | Lifecycle and dates update correctly, original published evidence remains readable |
| Minutes arrive later | Scheduled and decided details are visibly distinct with their own source |
| Provider returns a successful empty result | Existing coverage stays visible and a failure/review record is raised |
| Queue crashes between storage and acknowledgement | Retry skips duplicated canonical records and completes remaining stages |
| Model returns malformed JSON, a nonexistent locator or is offline | Draft is rejected or deferred. Official ingestion and direct search keep running. |
| Two records have the same donor or vendor spelling | No silent merge. Review includes identifiers, scope and primary records. |
| Filing appears as amendment, notice and downstream detail | Scoped totals match reviewed Sonoma rules and preserve all observations |
| One precinct intersects multiple districts or vintages | Show ambiguity and preserve each crosswalk relation |
| Unauthorized workspace tries evidence retrieval | No record, snippet, export or model context crosses workspace permissions |
| VPS restore drill | Restore catalog, evidence bytes, review status and pending jobs, then check representative citations |

## Research and documentation upkeep

Record each lookup with the exact source, date, named jurisdiction or authority, search interval and outcome. Capture official URLs and content hashes when acquisition is approved. Open a review record for uncertain identities, missing documents and ambiguous accounting. Recheck gaps after filing dates or clerk responses. Maintain a separate record for a proposed design decision with status, context, choice, rejected alternatives and review trigger. Keep original upstream files byte-identical and append new manifest entries for later revisions.

### Glossary

**SOV** is Statement of Votes. **IE** is independent expenditure. **FPPC ID** is the campaign finance identifier recorded with the filing. **Observation** is an as-filed or as-extracted assertion at a specific source location. **Evidence span** locates a supporting passage in one immutable version. **Counting treatment** records whether and how an observation contributes to a scoped total. **Coverage** describes the source and period examined and status of the relevant records.
