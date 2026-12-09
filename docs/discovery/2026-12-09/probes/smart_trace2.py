import sqlite3
DB = __import__("os").environ.get("DISCOVERY_ROOT", "./_discovery").rstrip("/") + "/" + r"sonoma_sebastopol_ro/sonoma.sqlite"
c = sqlite3.connect("file:" + DB.replace(chr(92), "/") + "?mode=ro", uri=True)
print("SMART notices linked:", c.execute("""select count(*), sum(k.evidence_id is not null) from digital_row d
 left join reader_digital_related_entries k on k.evidence_id=d.observation_id
 where d.fppc_id='1482098' and d.schedule='F497P1'""").fetchone())
print("SMART notices in money_records (non SON):", c.execute("""select ledger, count_status, count(*), sum(amount_cents) from money_records where fppc_id='1482098' and filing_key not like 'SON-FILING-%' group by 1,2""").fetchall())
print("SMART notice dates vs periods:", c.execute("""select min(transaction_date), max(transaction_date), min(filed), max(filed) from digital_row where fppc_id='1482098' and schedule='F497P1'""").fetchall())
# replicate verify checks read-only
checks=[('SELECT count(*) FROM digital_locator',[(11702,)]),('SELECT count(*) FROM digital_row',[(11488,)]),
('SELECT count(*),count(DISTINCT fppc_id) FROM reader_digital_periods',[(152,21)]),
('SELECT count(*) FROM reader_digital_entries WHERE money_id IS NOT NULL',[(315,)]),
('SELECT count(*),count(DISTINCT observation_id) FROM reader_digital_new_network',[(1026,1026)]),
('SELECT count(*),sum(entries),sum(itemized),sum(unitemized),sum(total),sum(unexplained) FROM reader_smart_digital_tieout',[(3,45,22197500,112500,22310000,0)]),
('SELECT count(*),count(DISTINCT donor_fppc_id) FROM reader_smart_receipt_sources',[(45,9)])]
for qq,w in checks:
    g=c.execute(qq).fetchall(); print("PASS" if g==w else "FAIL", qq[:70], g)
# reader_money row_key/record_id semantics
print("reader_money cols sample:", c.execute("select record_id,row_key,coverage,record_basis from reader_money where fppc_id='1482098' and schedule='A' limit 2").fetchall())
print("count_status distinct:", c.execute("select count(distinct count_status) from money_records").fetchone())
print("entities id prefixes:", c.execute("select substr(entity_id,1,instr(entity_id||'-','-')) p,count(*) from entities group by p order by 2 desc limit 12").fetchall())
print("roles sample:", c.execute("select role,count(*) from roles group by 1 order by 2 desc limit 15").fetchall())
print("reader_races kinds:", c.execute("select kind,count(*) from reader_races group by 1").fetchall())
print("relationships predicates:", c.execute("select predicate,count(*) from relationships group by 1 order by 2 desc limit 15").fetchall())
print("evidence corpus:", c.execute("select corpus,count(*) from evidence group by 1 order by 2 desc limit 10").fetchall())
print("workbench_review_log statuses:", c.execute("select status,count(*) from workbench_review_log group by 1").fetchall())
print("queue_recovery_document review:", c.execute("select review,count(*) from queue_recovery_document group by 1 order by 2 desc limit 8").fetchall())
print("race_coverage status:", c.execute("select status,count(*) from race_coverage group by 1").fetchall())
print("finance_identities review:", c.execute("select review_status,count(*) from finance_identities group by 1 order by 2 desc limit 8").fetchall())
