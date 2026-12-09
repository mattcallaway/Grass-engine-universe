import sqlite3
DB = __import__("os").environ.get("DISCOVERY_ROOT", "./_discovery").rstrip("/") + "/" + r"sonoma_sebastopol_ro/sonoma.sqlite"
c = sqlite3.connect("file:" + DB.replace(chr(92), "/") + "?mode=ro", uri=True)
rows = c.execute("""
select n.observation_id,
 (select count(*) from digital_row a where a.fppc_id=n.fppc_id and a.schedule='A' and a.sheet='A-Contributions'
    and a.amount_cents=n.amount_cents and a.transaction_date=n.transaction_date) exact_amt_date,
 (select count(*) from digital_row a where a.fppc_id=n.fppc_id and a.schedule='A' and a.sheet='A-Contributions'
    and a.amount_cents=n.amount_cents and a.transaction_date=n.transaction_date and a.counterparty=n.counterparty) exact_amt_date_name,
 (select count(*) from digital_row a where a.fppc_id=n.fppc_id and a.schedule='A' and a.sheet='A-Contributions'
    and a.item=n.item) same_tran_id
from digital_row n where n.fppc_id='1482098' and n.schedule='F497P1'""").fetchall()
from collections import Counter
print("notice candidate-match profile (exact_amt_date, +name, same_tran_id):", Counter((r[1],r[2],r[3]) for r in rows))
print("notice sum cents:", c.execute("select sum(amount_cents) from digital_row where fppc_id='1482098' and schedule='F497P1'").fetchone())
