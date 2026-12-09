"""Read-only discovery probe against legiscan_private @ fcd557a. Uses temp dirs only; no network."""
import json, os, sqlite3, sys, tempfile
from pathlib import Path
REPO = __import__("os").environ.get("DISCOVERY_ROOT", "./_discovery").rstrip("/") + "/" + r"legiscan_private"
tmp = Path(tempfile.mkdtemp(prefix="gr-probe-"))
os.environ["DATA_DIR"] = str(tmp); os.environ["API_KEY"] = ""
sys.path.insert(0, REPO)

from bill_research import topic_match_reason, personal_topic_tags, build_review_queue
from civic_tags import suggest_civic_topics
from job_manager import JobManager, CORPUS_JOB_TYPES
import civic_index

municipal_item = {  # synthetic local action, no LegiScan bill_id
    "action_key": "legistar:sonoma-county:file:2026-0337",
    "title": "Authorize preparation of CEQA and NEPA environmental review documents for a compost facility",
    "description": "Staff report recommends the Board authorize environmental review under the California Environmental Quality Act.",
    "subjects": "Environmental review; Solid waste",
}
topic = {"name": "CEQA", "terms": ["ceqa", "environmental quality act"], "required": [], "excluded": [], "auto_tag": True, "seen": []}
print("1 topic_match_reason(municipal):", repr(topic_match_reason(municipal_item, topic)))
print("2 personal_topic_tags(municipal):", personal_topic_tags(municipal_item, {"ceqa": topic}))
print("3 suggest_civic_topics(municipal):", [t["topic"] for t in suggest_civic_topics(municipal_item, limit=None)])
try:
    build_review_queue([], {}, [("ceqa", topic, [municipal_item])], {}, __import__("datetime").date(2026, 12, 9))
    print("4 build_review_queue(municipal): OK")
except Exception as e:
    print("4 build_review_queue(municipal): FAILS", type(e).__name__, e)

jm = JobManager(str(tmp / "jobs.db"))
try:
    jm.enqueue_job("municipal_discovery", "sonoma-county", "calendar", {"window_days": 90})
    print("5 enqueue municipal job: accepted")
except ValueError as e:
    print("5 enqueue municipal job: REJECTED", e)
print("   CORPUS_JOB_TYPES =", CORPUS_JOB_TYPES)
jid = jm.start_job("incremental_refresh", "CA", "2172")  # inline legislative run holds the lock
qid = jm.enqueue_job("calendar_refresh", "", "WATCHLIST", {"bills": [1]})
print("6 claim while legislative job RUNNING ->", jm.claim_next_job())
jm.finish_job(jid, "SUCCESS")
print("7 claim after it finishes ->", (jm.claim_next_job() or {}).get("job_type"))

# civic index: build a minimal corpus, add a foreign (municipal) assignment, rebuild
corpus = tmp / "bills.db"
with sqlite3.connect(corpus) as c:
    c.execute("CREATE TABLE bills (bill_id INTEGER PRIMARY KEY, jurisdiction TEXT, title TEXT, description TEXT, subjects TEXT)")
    c.execute("INSERT INTO bills VALUES (1,'CA','CEQA: exemptions for housing','Amends the California Environmental Quality Act','Environment')")
civic_index.rebuild_civic_index(corpus)
with sqlite3.connect(tmp / "civic_tags.db") as c:
    c.execute("INSERT INTO assignments (tag, bill_id, evidence) VALUES ('Environment', -1, '[]')")
    before = c.execute("SELECT count(*) FROM assignments WHERE bill_id=-1").fetchone()[0]
civic_index.rebuild_civic_index(corpus)
with sqlite3.connect(tmp / "civic_tags.db") as c:
    after = c.execute("SELECT count(*) FROM assignments WHERE bill_id=-1").fetchone()[0]
    cols = [r[1] for r in c.execute("PRAGMA table_info(assignments)")]
print(f"8 civic_tags.db assignments cols={cols}; non-bill row before rebuild={before}, after={after}")
print("probe dir:", tmp)
