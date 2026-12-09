"""Synthetic CivicData probe (no real voter data). Imports the same synthetic CSV twice."""
import csv, json, sys, tempfile
from pathlib import Path
sys.path.insert(0, __import__("os").environ.get("DISCOVERY_ROOT", "./_discovery").rstrip("/") + "/" + r"local_voter_file_app")
from core.database import Database
from core.importer import Importer

tmp = Path(tempfile.mkdtemp(prefix="civic-probe-"))
src = tmp / "synthetic.csv"
rows = [
    {"VoterID": "SYN-0001", "First": "Alex", "Last": "Example", "Street": "1 Test Way", "City": "Testville", "Zip": "00000", "Party": "X", "Precinct": "P1", "Gen2024": "V"},
    {"VoterID": "SYN-0002", "First": "Alex", "Last": "Example", "Street": "9 Other Rd", "City": "Testville", "Zip": "00000", "Party": "Y", "Precinct": "P2", "Gen2024": ""},
]
with src.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
mapping = {"First": "first_name", "Last": "last_name", "Street": "address_part", "City": "city", "Zip": "zip",
           "Party": "party", "Precinct": "precinct", "Gen2024": "history_Election"}  # VoterID left unmapped (no target column exists)
db = Database(str(tmp / "voter_data.db"))
imp = Importer(db)
print("import 1:", imp.import_file(str(src), "CA", "Synthetic", mapping))
print("import 2:", imp.import_file(str(src), "CA", "Synthetic", mapping))
print("voters rows:", db.query("select count(*) n from voters")[0]["n"], "files rows:", db.query("select count(*) n from files")[0]["n"])
print("voter columns:", [r["name"] for r in db.query("pragma table_info(voters)")])
print("source id only in raw_data:", json.loads(db.query("select raw_data from voters limit 1")[0]["raw_data"]).get("VoterID"))
print("FTS prefix 'exam*' hits:", db.query("select count(*) n from voters v join voters_fts f on v.id=f.rowid where voters_fts match 'exam*'")[0]["n"])
print("files.filename stores full path:", db.query("select filename from files limit 1")[0]["filename"].startswith(str(tmp)))
