import sqlite3
DB = __import__("os").environ.get("DISCOVERY_ROOT", "./_discovery").rstrip("/") + "/" + r"sonoma_sebastopol_ro/sonoma.sqlite"
c = sqlite3.connect("file:" + DB.replace(chr(92), "/") + "?mode=ro", uri=True)
def q(label, sql, *a):
    cur = c.execute(sql, a)
    print("##", label, [d[0] for d in cur.description])
    for r in cur.fetchall():
        print("  ", r)
q("tieout", "select report_id,filing_key,filed,start,end,entries,itemized,unitemized,total,unexplained,line1,line2,line3 from reader_smart_digital_tieout order by start")
q("export_recon", "select filing_key,filed_date,summary_export_row,period_start,period_end,reported_cents,cumulative_cents,item_count,itemized_cents,difference_cents,raw_row_count,distinct_filed_ids,raw_itemized_cents,amount_mismatches,date_exceptions,verification from reader_smart_export_reconciliation order by period_end")
q("receipt_sources by filing", "select filing_key,count(*),count(distinct observation_id),sum(amount_cents),group_concat(distinct count_status),group_concat(distinct donor_category),group_concat(distinct source_tab) from reader_smart_receipt_sources group by filing_key")
q("money_records SMART", "select filing_key,ledger,schedule,count_status,count(*),sum(amount_cents) from money_records where fppc_id='1482098' group by 1,2,3,4")
q("money row_key prefix", "select substr(row_key,1,instr(row_key,'-')) p,count(*) from money_records group by p")
q("count_status global", "select count_status,count(*) from money_records group by 1")
q("filings SMART", "select filing_key,form,filed_date,version,extraction_status from filings where fppc_id='1482098'")
q("digital periods SMART", "select report_id,schedule,start,end,filed,version,versions from reader_digital_periods where fppc_id='1482098' order by start")
q("digital entries SMART treatment", "select report_id,schedule,treatment,count(*),sum(amount_cents),sum(money_id is not null) from reader_digital_entries where fppc_id='1482098' group by 1,2,3")
q("committee", "select fppc_id,entity_id,committee_type,coverage_status from committees where fppc_id='1482098'")
q("target lookup", "select source_key,report_key,verification from target_form_460_lookup where fppc_id='1482098'")
q("finance_rows key sample", "select row_key,source_tab,row_number from finance_rows where row_key like 'SON-%' limit 3")
q("multi-version periods overall", "select count(*) from reader_digital_periods where versions>1")
q("related entries", "select relationship,count(*) from reader_digital_related_entries group by 1")
