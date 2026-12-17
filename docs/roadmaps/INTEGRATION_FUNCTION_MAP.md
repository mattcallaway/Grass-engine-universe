# Universe integration function map

## Use the indexes already in the repository

| Existing reference | What it answers |
|---|---|
| [Application atlas](../01_Application_Atlas.md) and [source inventory](../source_inventory.tsv) | Which application owns a capability, and which revision or archive the inspection used |
| [Python symbol index](../python_index.tsv) | Which modules and symbols existed at the indexed snapshot |
| [Caller and callee map](../discovery/2026-12-09/02_Caller_Callee_Map_and_Contracts.md) | Which application entry points call which functions, services, and stores |
| [Schema and ID dictionary](../discovery/2026-12-09/03_Schema_and_ID_Crosswalk.md), [field crosswalk](../discovery/2026-12-09/field_crosswalk.tsv), and [Sonoma SQLite atlas](../sonoma_sqlite_atlas.tsv) | How identifiers and fields translate and where evidence, units and write ownership belong |
| [Policy Trackr techmap](https://github.com/mattcallaway/legiscan_private/tree/fcd557aac69150ccd270e3fc463118d688945028/docs/techmap) and [data dictionary](https://github.com/mattcallaway/legiscan_private/blob/fcd557aac69150ccd270e3fc463118d688945028/docs/DATA_DICTIONARY.md) | Native reference architecture for the legislative app and cache |

Keep the historical indexes pinned to their observed source versions. For example, the older Python index has Policy Trackr files from `8317430`. The existing caller/callee map documents the production-oriented baseline at `fcd557a`. The [integration function crosswalk](INTEGRATION_FUNCTION_CROSSWALK.tsv) adds the relevant prototype symbols from `bee0e1f` plus pinned Sonoma Reader functions and views. Its `proposed_universe_symbol` values are working names for contracts. They are not claims of implemented code. Use it alongside the [standalone stages](STANDALONE_IMPLEMENTATION_STAGES.md).

## Merge at contracts and ownership boundaries

Grass Engine Universe owns the issue register, publication, evidence review, and search. Use selected parts of the Policy Trackr pilot as porting references. Policy Trackr continues to own its app, corpus, auth, quota, and jobs. Sonoma Reader owns finance source assembly and calculations. The integration accepts snapshot exports or official municipal evidence at explicit boundaries. The first local workflow can run without invoking another app's runtime.

```mermaid
flowchart LR
    L["Legislative fixture"] --> N["Universe normalization"]
    M["County evidence"] --> N
    N --> S["Stage observations"]
    S --> P["Verify and publish"]
    P --> R["Issue search and citations"]
```

| Disposition | Decision |
|---|---|
| **Port** | Bring over small, tested semantics where the dependency is local. Reuse migration, ordering and review patterns with credit to the source revision. |
| **Adapt** | Translate the source schema, identity and locator to Universe types before entering its register. Cover the translation with a fixture. |
| **Own** | Universe provides its transaction, publishing invariant, read path and analyst workflows. Fix known prototype gaps in the Universe implementation. |
| **Leave upstream** | Keep database writers, refresh jobs, identity and quota systems, and Sonoma Reader calculations with their present owners. Reuse an interface or export only where a Universe workflow needs it. |

## The first functions that need to work together

1. **Read the legislative source.** Use `issue_register.project_cache` and `_cached_actions` as reference for a Universe adapter, proposed as `adapters.legislative.project_snapshot`. Extract source reading and field normalization from the pilot's mixed read/write routine. A read-only snapshot is translated into normalized observations and a coverage record. The adapter hands those to the Universe register.
2. **Stage and publish through one contract.** Keep the existing prototype ordering and version behavior as a test reference, then port the relevant `_stage`, `publish_batch` and `verify_register` behavior. Proposed Universe entry points are `register.stage_batch`, `register.publish_batch`, and `register.verify`. Compare the exact action/version set against its selected batch in both directions. A valid but wrong version, missing or extra row, interrupted write, or ambiguous inherited selection must fail verification. Keep the prior published view available.
3. **Add the manual County record through the same contract.** Use `import_municipal`, `_municipal_citation` and the County seed as references. The adapter proposes distinct agenda matter and meeting occurrence identities. Both the staff proposal and recorded action get evidence scoped by artifact version, locator and role. Replace the pilot's URL-inequality test with a version/locator/role test. Individual vote coverage remains a different claim. A substantive local action can appear without a legislative link.
4. **Read the register and evidence by version.** Use `read_actions`, `read_action_versions` and `read_evidence` as references for the Universe timeline and citation viewer. Show current publication, newer staged work, gaps, and disputes as distinct states. Older citations remain resolvable after restore.
5. **Qualify classification and finance separately.** Adapt `suggest_civic_topics` as a baseline and compare it with local LLM suggestions against the same cited input spans. Only Universe review can change shared classifications. For finance, export scoped rows from the pinned Sonoma Reader views and verify the SMART control before making an amount visible. Reader HTML generation and source import stay upstream.

## Reuse boundaries to test explicitly

- Trackr's `rebuild_civic_index` deletes and rebuilds its bill assignments. Keep it upstream even if Universe reuses a pure matcher or vocabulary. Verify that Universe's manual decisions survive classification reruns.
- Trackr's `JobManager.claim_next_job` previously claimed a synthetic municipal row in a disposable shared queue. Reuse the bounded retry and lease pattern in a separate Universe municipal job store after the manual pilot.
- Preserve legislative `(jurisdiction, session, native ID)`, municipal `(authority, body, meeting, occurrence)`, and finance `(edition, filing version, row key)`. Give any proposed crossover its own evidence and review state. A shared topic alone never creates a crossover.
- The pinned Sonoma archive with SQLite SHA-256 `0b18d2a4d5471c75613a35eb500b8f612950089b9c25b3a15809ee714357b570` supplies the four SMART views. Use the three checked control periods and distinguish $221,975 itemized from $1,125 unitemized. Preserve the original Schedule A verification gap. Do not read transaction totals out of Reader HTML.

## First implementation checkpoint

Implement three small local paths first: a legislative fixture adapter, the Universe stage/publish/verify path, and read-back with an exact evidence reference. Prove replay, mismatch detection and restore on a disposable DB, with zero LegiScan calls and byte-identical fixture input. After those pass, adapt the real County case and prove that both source types reach the same timeline. Update the crosswalk with real Universe paths and signatures once each target exists. Classification, automated acquisition and finance follow the ordered gates in the standalone plan.

For every port, record the upstream revision and signature, the destination and owner, the fields and side effects crossing the boundary, and a regression or fixture proving equivalence or the intended change. Keep the source inventories and generated indexes as revision-bound references.
