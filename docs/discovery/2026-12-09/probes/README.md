# Discovery probes

Read-only or temp-directory scripts used as evidence for the 2026-12-09 discovery. They make no network calls and never write to source databases.

Set `DISCOVERY_ROOT` to a folder containing read-only clones `legiscan_private/` and `local_voter_file_app/`, plus `sonoma_sebastopol_ro/` (the pinned Sonoma package extracted without `sources/`; private, not in Git).

| Script | Evidence for | Run with |
|---|---|---|
| `probe_policy_trackr.py` | 02 §4: matcher on a local item, review-queue `KeyError`, queue type rejection, single-lane claim, civic index wipe | Python with `legiscan_private/requirements.lock` installed |
| `probe_civicdata.py` | 03 §6: synthetic re-import duplicates, source ID only in `raw_data`, FTS prefix search | Standard library |
| `sonoma_inspect.py` | 01 inventory counts, integrity, imports | Standard library |
| `smart_trace.py`, `smart_trace2.py` | 03 §5: SMART Measure B control and verifier assertions | Standard library |
| `smart_notices.py` | 03 §5: unlinked Form 497 notices | Standard library |
