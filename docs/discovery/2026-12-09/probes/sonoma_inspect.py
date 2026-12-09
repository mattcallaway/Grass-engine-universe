import sqlite3, sys
DB = __import__("os").environ.get("DISCOVERY_ROOT", "./_discovery").rstrip("/") + "/" + r"sonoma_sebastopol_ro\sonoma.sqlite"
c = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
print("user_version", c.execute("pragma user_version").fetchone(), "quick", c.execute("pragma quick_check").fetchone())
print("fk_violations", len(c.execute("pragma foreign_key_check").fetchall()))
for t, n in c.execute("select type,count(*) from sqlite_master group by type"):
    print(t, n)
for t in ['entities','filings','relationships','money_records','committees','evidence','imports','digital_row','digital_registry','drive_receipts','workbench_review','queue_recovery_document','finance_identities','roles','mentions','reader_races','race_coverage']:
    print(t, c.execute(f'select count(*) from "{t}"').fetchone()[0])
print("imports cols", [r[1] for r in c.execute("pragma table_info(imports)")])
print("imports rows", c.execute("select source, filename from imports").fetchall())
print("indexes", c.execute("select name, tbl_name from sqlite_master where type='index' and name not like 'sqlite_autoindex%'").fetchall())
print("tables with FK", [r[0] for r in c.execute("select name from sqlite_master where type='table' and sql like '%REFERENCES%'")])
print("usage_guide topics", [r[0] for r in c.execute("select topic from usage_guide")])
