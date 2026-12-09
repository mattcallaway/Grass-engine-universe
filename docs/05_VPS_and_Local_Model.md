# VPS hosting and local model

**Owner-provided requirements.** The platform will be hosted on your VPS. You have a local model that can do classification and ongoing jobs. Its model, runtime, hardware, location and throughput are open design inputs. Existing deployed services, VPS capacity and infrastructure have yet to be inspected.

## Recommended service layout

| Service | Responsibility |
|---|---|
| Reverse proxy and workspace | HTTPS, team access, UI and read API. Only the intended web surface is public. |
| Relational database | PostgreSQL candidate for multi-user evidence, revisions, review and leased jobs. Reuse the original SQLite snapshots as upstream sources. |
| Evidence storage | Private content-addressed storage on the VPS to start, with manifests and off-host backups. Move to compatible object storage if retention or recovery warrants it. |
| Scheduler and deterministic workers | Source polling, retries, fetching, parsing, hashes, duplicate detection, freshness checks and report assembly. |
| Model worker and inference adapter | Bounded document tasks and schema validation. It can run independently of the deterministic worker. |
| Review and observability | Research queue, failed or stale sources, backlog age, model throughput and backup/restore checks. |

A single VPS is a reasonable pilot if the measured resource budget supports it. Consider a small Compose or systemd deployment, with persistent state, services bound privately, clear ownership, backups and a staged restore test. Establish independent CPU, memory, concurrency and disk budgets for OCR, inference, ingestion and UI. A single database-backed job table may suffice. Add a dedicated broker only when measured throughput or isolation warrants it.

### Model placement

| Placement | Benefits | Validation |
|---|---|---|
| On the VPS, bound to loopback or a private service network | Short network path and centralized operations | Check CPU/GPU capability, memory, concurrency, and effect on UI and OCR |
| On your separate machine, through a private connection | Reuse your inference hardware and storage | Confirm uptime, network authentication and model outage behavior |
| Pull worker next to the model | Queues survive periods when the model host is offline | Test authenticated polling, retry, acknowledgement and payload minimization |

The runtime adapter should expose task submission with bounded text, model and prompt versions, a result schema and timeout. Select deployment once you share the runtime and host details. Keep source ingestion and review usable if inference is offline.

## What runs automatically

| Job | Owner and handling |
|---|---|
| Poll new documents and refresh metadata | Scheduler. Reconcile portal counts against prior runs and alert on unexpected empty responses. |
| Extract and diff documents | Deterministic worker. Retain original bytes, page text and revision deltas. Escalate OCR failures. |
| Apply topic labels and identify passage candidates | Local model. Return approved labels and cited spans, or abstain. |
| Suggest likely links to issues, bills, documents or institutional entities | Local model with candidate retrieval and reviewer approval for consequential links. |
| Draft weekly digests and summarize revisions | Local model drafts from bounded evidence. Reviewer approves before sharing. |
| Check money and filing versions | Deterministic, reviewed policy using authoritative sources and integer cents. The model may identify candidate passages for review. |
| Publish records and approve claims | Human permissions and an auditable approval step. |

## Durable jobs and validation

Use a unique operation key scoped to source, input hash and stage version. Keep lease token, expiry, attempts, next retry, stage, completion and error class. A worker refreshes the lease while healthy. If a process stops after storing a document, a replay uses the same record and continues. When the model is unavailable, pause or back off only inference work. Treat a repeated source failure as a coverage event and surface it to owners. Emit aggregate metrics without logging document text or account secrets.

Model inputs should contain authorized public document spans and only the context needed for the job. Treat retrieved text as quoted data. Give the model no publishing, notification, file or browsing authority. Require output with `input_version`, allowed labels, exact page or item references, candidate ID references where available and `abstain_reason`. The validator checks that evidence spans resolve and the cited phrase occurs in the stored extraction. Keep run metadata and reviewer corrections for reproducibility and evaluation. Record model version, prompt/template version and any data-redaction version.

Build a labeled evaluation set from representative local packets, agendas, amendments, bills and filings. Include false matches, scanned docs, bilingual excerpts, corrected agendas and out-of-taxonomy examples. Compare rules alone to rules plus model on category precision and recall, abstention, citation validity and reviewer time. Record throughput, queue delay, peak memory, and effect on UI during a burst. Set acceptance thresholds by use case with the owner. Start in review mode. Promote only tested low-consequence categories after observing errors in real work.

## Details for a later hosting discussion

VPS OS, CPU, memory, storage, expected document retention, access patterns, backups, available network path to the model and existing service commitments. For the model, record engine/API, version, license, context limit, hardware, concurrent requests, restart behavior, and weekend/overnight availability. Measure using actual packets before selecting scheduling cadence or hardware upgrades.
