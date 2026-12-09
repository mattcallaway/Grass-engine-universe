# 05 — Municipal engine: what to build

**Nothing executable exists for municipal records** in any inspected repository. Policy Trackr's `hearing_calendar.py` only normalizes LegiScan bill calendars; the legacy WordPress RSS/ICS importer was not found. Source observations below come from the Universe specs (`Grass_Engine_Sonoma_and_Santa_Rosa_Calendar_Ingestion_Spec.md`, `Grass_Engine_Municipal_Source_Fallback_and_Universal_Intake.md`), which recorded browser inspection and HTTP 403 from a command-line client. None of it is VPS-verified.

## 1. End-to-end path: VPS cron → worker → shared register

```mermaid
flowchart TD
  CRON["VPS cron / systemd timer every 4 h · cli.py --task municipal-discover (NEW)"] --> ENQ["JobManager.enqueue_job(lane='municipal', type='muni_discover', target=source_id, dedupe_key) · (ADAPTED job_manager.py:136)"]
  UI["Streamlit: Check now / backfill / upload (NEW pages)"] --> ENQ
  ENQ --> Q[("jobs.db system_jobs · + lane, priority, dedupe_key, not_before")]
  MW["cli.py --task municipal-worker (NEW) · own lock jobs.db.municipal-lock; CorpusManager never constructed"] -->|"claim_next_job(lane='municipal')"| Q
  MW --> D["muni_discover: adapter.list_meetings(window) · → listing snapshot, source_records, meetings (upsert)"]
  D -->|"per new/changed meeting"| ENQ2["enqueue muni_meeting(meeting_id, listing_hash)"]
  ENQ2 --> Q
  MW --> M["muni_meeting: detail page → agenda items, document links, statuses"]
  M --> A["muni_acquire(document link): GET → retrieval → sha256 → evidence store → document_version"]
  A --> X["muni_extract(version): HTML/PDF text → evidence_locators; OCR if no text layer"]
  M --> H["muni_history(item): HistoryDetail → motion, result, vote_event, member_votes (gated)"]
  X --> N["normalize: agenda_item ⇄ minutes action; public_actions (scheduled / proposed / adopted …)"]
  H --> N
  N --> C["muni_classify(action, version): Topic rules + civic dictionary via adapter dict · (REUSED bill_research / civic_tags)"]
  C --> R[("register.db: classifications, issue_memberships (suggested)")]
  N --> XR["citation extractor: 'AB 123', 'SB 45 (2025)' → candidate record_links · lookup in bills.db cache only"]
  XR --> R
  N --> COV["coverage_records: discovery / document / extraction / vote / classification states"]
  R --> REV["Review Inbox (NEW): accept / reject / lock / enter / upload"]
  REV --> R
```

Rules that keep legislative behavior unchanged: separate lane and lock; municipal worker passes no API key; no writes to `bills.db` or `civic_tags.db`; short write transactions to `register.db`; downloads and extraction run outside any transaction.

## 2. Components

| Component | Responsibility | Reuse | New |
|---|---|---|---|
| Source registry | One row per (jurisdiction, body, record family): landing URL, adapter, allowed hosts, tz, cadence, backfill window, page/download caps, owner, last success per stage | — | `sources` table, admin form |
| Legistar HTML adapter | County (`sonoma-county.legistar.com`) and Santa Rosa (`santa-rosa.legistar.com`) configs | None | Parser for `gridCalendar_ctl00` / `gridUpcomingMeetings_ctl00` rows (`rgRow`/`rgAltRow`), heading-mapped columns, `MeetingDetail.aspx` ID+GUID, `lstYears`/`lstBodies` controls, pager; detail anchors `hypAgenda`, `hypMinutes`, `hypAgendaHTML`, `hypMinutesHTML`, `hypExtra2`; statuses `lblAgendaStatus`, `lblMinutesStatus`; items grid `gridMain_ctl00`; `View.ashx` roles `M=A/M/E2/AADA/MADA/F`; History link from `radopen('HistoryDetail.aspx?…')` literal (validated, not executed) |
| Granicus feed adapter | Santa Rosa agenda/minutes RSS (`view_id=5`), County archive (`view_id=2`) | — | Discovery-only aliases (event_id, clip_id); never counted as an acquired document |
| Page client | Polite GET with per-source rate limit, `Retry-After`, conditional requests, media-type validation, HTML-error-instead-of-PDF detection | `requests` already pinned | Client + preflight; optional headless browser only if postbacks require it and publisher permits |
| Evidence store | Content-addressed bytes, dedupe by hash, separate source relationships for identical files on two items | Pattern from Sonoma `digital_filings.py:74-80` | Store + `documents`/`document_versions`/`retrievals` |
| Extraction | HTML text, PDF text layer with page numbers and printed labels, OCR fallback | `_BillTextParser` (`bill_research.py:32`) for visible HTML text | PDF/OCR extractor with version stamp |
| Normalizer | Meetings, items, motions, outcomes, vote events, consent scope; agenda ⇄ minutes matching by provider item ID first | — | New |
| Classifier bridge | Build `{title, description, subjects}`; call matcher; write versioned classifications | `topic_match_reason`, `personal_topic_tags`, `suggest_civic_topics` | Adapter + persistence |
| Cross-reference extractor | Exact bill citations with session resolution against the cache | `search_bills(query=…, jurisdiction_filter=['CA'])` read-only | Parser + `record_links` |
| Universal intake | Upload/link/paste/cited entry, split bundles, role/body/meeting guesses | `resolve_attachment` path safety | Page + pipeline entry |
| Coverage queue | Record-level and source-level states with reasons and actions | None-vs-[] convention (`hearing_calendar.py:43`) | `coverage_records`, UI |

## 3. Example chains (first pilots)

### Sonoma County — 2026-06-02 meeting, item 6 (file 2026-0576)

| Step | Source surface | Stored as | Deterministic? |
|---|---|---|---|
| Discover meeting | Calendar row with `MeetingDetail.aspx?ID=1351011&GUID=8A413A62-…` | `meetings` (legistar:sonoma-county:event:1351011), GUID alias | Yes |
| Agenda / minutes / addendum | Detail anchors `hypAgenda`, `hypMinutes`, `hypExtra2` → `View.ashx?M=A|M|E2…` | `documents` role agenda/minutes/addendum; versions by hash; status Final | Yes (link roles); status text verbatim |
| Item | `gridMain_ctl00` row: File # 2026-0576, agenda number 6, type, title | `agenda_items` + `source_records(kind=matter)` | Yes |
| Supporting docs | `LegislationDetail.aspx` attachments `View.ashx?M=F…` | documents role staff_report/attachment | Role by label: needs review when label is generic |
| Outcome | Action + Result columns on finalized meeting | `motions.result='Pass'` (as published) | Yes |
| Named votes | `HistoryDetail.aspx?ID=36715681&GUID=EE1D61DF-…`: consent vote scope, five "Aye" | `vote_events(scope='consent')`, 5 `member_votes(response_raw='Aye', response='yes')` | Parsing yes; **person → officeholder needs reviewed identity link + term date** |
| Register | Action "approved (consent)" dated 2026-06-02, County Board | `public_actions` level Local | Yes |
| Topic | Title + staff report excerpt → matcher | `classifications` suggested | Suggestion automatic; acceptance reviewed (or auto-accept for validated deterministic rules) |

### Santa Rosa — 2026-10-13 meeting, item 13.1 (file 26-0691)

Same chain; agenda packet column empty ⇒ show "combined packet unavailable" and build the item-level packet index from the file page; History shows seven "Yes" under a consent vote; accessible minutes (`M=MADA`) identify included consent items, allowing the consent motion to link to every listed item once (stored once, linked many).

### Santa Rosa — 2026-11-17 (draft minutes)

Final-revised agenda; minutes status Draft ⇒ document stored as `draft_minutes`; Action/Result blank ⇒ outcome `unknown`, follow-up scheduled; a later meeting's agenda item approving these minutes is a **separate** action on the later meeting, linked by `record_links(approves_minutes_of)`.

## 4. Deterministic vs review vs unverified

| Deterministic (auto-publish once fixtures pass) | Needs review | Unverified from the VPS today |
|---|---|---|
| Provider IDs, GUIDs, URLs, link roles, hashes, retrieval metadata | Agenda item ⇄ minutes action match without provider item ID | Whether calendar GET succeeds (CLI saw 403) |
| Meeting date/time as published, body from tenant + filter | Attachment role for generic labels ("Attachment 1") | Whether `lstYears`/`lstBodies` postbacks work with a plain HTTP client |
| Document status text and transitions | Person → officeholder identity (always) | Whether `HistoryDetail.aspx` is fetchable without session cookies |
| Item File #, agenda number, title, type | Topic acceptance beyond validated deterministic rules | Granicus document links (direct requests returned 403 for viewer links) |
| Outcome text as published ("Pass", "Approved") | Consent scope when minutes text and History disagree | Rate limits and robots policy under the worker identity |
| Named responses in a History table | OCR-derived text and any scanned minutes vote list | Archive depth and pagination behavior |
| Exact bill citation strings | Session resolution when the citation omits year | — |

## 5. Displaying and recovering missing data

| Situation | Register display | Recovery actions (from the record) |
|---|---|---|
| Agenda only | "Scheduled / proposed", cited to agenda item | Upload minutes · Add official link |
| Draft minutes | Draft evidence badge; outcome unknown; next check date | Retry now · Upload approved minutes |
| Outcome without named votes | Outcome with citation + "Individual votes unavailable" (or "Roll call not taken" when stated) | Enter named votes from source · Upload vote record |
| Vote page blocked | Keep known outcome; vote coverage "Source unavailable (HTTP 403, last tried …)" | Retry · Add official link · Paste excerpt · Upload |
| Calendar scan failed | Source/date-range gap, last good snapshot retained, "stale since …" | Retry scan · Manual meeting entry |
| Extraction incomplete | Affected pages listed | Retry extraction · Upload clearer copy · Paste text · Enter from source |
| Classification pending/failed | Evidence searchable; "Unclassified" chip | Retry classifier · Review suggestions · Classify manually (lockable) |
| Sources disagree | Both observations with citations; earlier verified value kept with conflict marker | Reviewer reconciles field |

Manual entries without a citable source are saved as **internal drafts** and never appear as verified. A blank vote cell is never rendered; an operator's "not applicable" is a separate state with reason and provenance.

## 6. Retry and idempotency

- **Dedupe keys:** discovery `(source_id, window_start, window_end, adapter_version)`; meeting `(meeting_source_record, listing_hash)`; acquisition `(document_link_key, conditional_headers)`; extraction `(document_version_id, extractor_version)`; classification `(target, target_version, taxonomy_version, method_config)`.
- **Checkpoints:** a unit is marked done only after its output rows commit; bytes are written to the store before the DB row (orphan bytes are harmless, orphan rows are not).
- **Retry policy:** transient (timeouts, 429, 5xx) back off with `not_before`; access denied (403) becomes a coverage gap after N attempts plus a manual-intake task; parse errors quarantine the snapshot for review. Repeated failure notices deduplicate by `(source, field, record/window)`.
- **Same URL, new bytes:** new `document_version`; previous version and its citations remain; affected memberships flagged for review.
- **Empty listing with HTTP 200:** quarantined; never published as "no meetings".

## 7. VPS preflight before enabling cron

Run once from the VPS under the worker's service account, read-only, recording status, redirect chain, media type, byte count and hash (no parsing into production tables):

1. County and Santa Rosa `Calendar.aspx` default view; body/year filter round-trip.
2. One `MeetingDetail.aspx` per pilot fixture in §3 above (plus the spec's County 2026-11-03 fixture).
3. One `View.ashx` agenda, minutes, addendum/accessible minutes, and one `M=F` attachment.
4. Both `HistoryDetail.aspx` pilot pages.
5. Santa Rosa Granicus agenda and minutes RSS and one linked document.

Choose the client (plain HTTP vs headless browser) from the results. If access fails, enable manual intake for that body and record the failure as coverage, not zero.

## 8. Which pieces reuse Policy Trackr

| Reuses existing modules | Genuinely new |
|---|---|
| Job table, lease/heartbeat/fencing, migration helper, CLI task pattern | Lanes, priority, `job_units`, municipal handlers |
| Topic matcher, private auto-tags, civic dictionary | Classification persistence, review decisions, locks |
| Private workspace store for user watches/notes on new keys | Register views, Review Inbox, Research Queue, Meetings & Decisions page |
| `search_bills` for cache-only citation lookup | Citation parser, `record_links`, session resolution |
| Auth/session (after AUD-0006 fix) for editor/reviewer roles | Reviewer permission checks on new actions |
| Restore rehearsal tool (extend to `register.db` + evidence store) | Evidence store, preflight, adapters, extraction, normalizer, intake, coverage |
