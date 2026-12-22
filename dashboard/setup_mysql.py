"""Member 5: load the approved final CSV files into Member 3's MySQL schema.
Existing nonempty database tables are never overwritten.
"""
import csv, getpass, sys, json, argparse
from pathlib import Path
from decimal import Decimal
from datetime import timedelta
from collections import Counter

ROOT=Path(__file__).resolve().parent.parent
MEMBER3=ROOT/'Member_3_Database_Engineering'
DB='Banking_Transaction_System'
TABLES={
 'Customers':('clean_customers.csv','customer_id customer_name email phone_number city state registration_date'.split(),320),
 'Branches':('clean_branches.csv','branch_id branch_name city state branch_manager'.split(),12),
 'Accounts':('clean_accounts.csv','account_id customer_id account_type branch_name account_open_date account_status available_balance'.split(),418),
 'Transactions':('final_transactions.csv','transaction_id account_id transaction_date transaction_time transaction_type transaction_amount transaction_mode merchant_name transaction_location transaction_status'.split(),1258)
}
def norm(c,v):
    if v is None or v=='': return None
    if c in {'transaction_amount','available_balance'}: return Decimal(str(v)).quantize(Decimal('0.01'))
    if c in {'registration_date','account_open_date','transaction_date'}: return str(v)[:10]
    if c=='transaction_time' and isinstance(v,timedelta):
        sec=int(v.total_seconds()); return f'{sec//3600:02}:{sec//60%60:02}:{sec%60:02}'
    return str(v)
def load_csv(folder):
    result={}
    for name,(file,cols,count) in TABLES.items():
        with (folder/file).open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            if not set(cols).issubset(reader.fieldnames or []): raise ValueError(f'{file}: expected schema not found')
            rows=[tuple(norm(c,row[c]) for c in cols) for row in reader]
        if len(rows)!=count or len({r[0] for r in rows})!=count: raise ValueError(f'{file}: unexpected count or duplicate IDs.')
        result[name]=rows
    a={r[0]:r for r in result['Accounts']}
    customers={r[0] for r in result['Customers']}; branches={r[1] for r in result['Branches']}
    if not all(r[1] in customers and r[3] in branches for r in a.values()): raise ValueError('Invalid master references')
    if not all(r[1] in a and r[5]>0 for r in result['Transactions']): raise ValueError('Invalid transactions')
    return result
def summarize(rows):
    t=rows['Transactions']; statuses=Counter(r[9] for r in t)
    posted={k:sum((r[5] for r in t if r[4]==k and r[9]=='success'),Decimal('0')) for k in ('debit','credit')}
    if statuses!={'success':1116,'failed':108,'pending':34}: raise ValueError('Unexpected status counts')
    if posted!={'debit':Decimal('1951875.64'),'credit':Decimal('807734.66')}: raise ValueError('Unexpected successful amounts')
    return {'customers':len(rows['Customers']),'branches':len(rows['Branches']),'accounts':len(rows['Accounts']),'transactions':len(t),
        'successful':statuses['success'],'failed':statuses['failed'],'pending':statuses['pending'],
        'successful_debit':str(posted['debit']),'successful_credit':str(posted['credit']),
        'successful_total':str(sum(posted.values())),'success_rate_percent':round(statuses['success']/len(t)*100,2)}
def verify_reference(rows, base):
    t=rows['Transactions']; acr={r[0]:r[3] for r in rows['Accounts']}
    sels={
      '05_Payment_Mode.csv':('transaction_mode',lambda r:r[6]),
      '06_Branch_Activity.csv':('branch_name',lambda r:acr[r[1]]),
      '10_Daily_Trends.csv':('transaction_date',lambda r:r[2]),
      '11_Monthly_Trends.csv':('transaction_month',lambda r:r[2][:7])}
    for filename,(key,group) in sels.items():
        groups={}
        for r in t: groups.setdefault(group(r),[]).append(r)
        with (base/filename).open(encoding='utf-8-sig',newline='') as f: ref=list(csv.DictReader(f))
        if set(groups)!={x[key] for x in ref}: raise ValueError(f'Group mismatch: {filename}')
        for x in ref:
            rr=groups[x[key]]
            if len(rr)!=int(x['total_transactions']): raise ValueError(f'Count mismatch: {filename}')
            amt=sum((r[5] for r in rr if r[9]=='success'),Decimal(0))
            if amt!=Decimal(x['successful_amount']): raise ValueError(f'Amount mismatch: {filename}')
            for status,col in [('success','successful_transactions'),('failed','failed_transactions'),('pending','pending_transactions')]:
                if col in x and sum(r[9]==status for r in rr)!=int(x[col]): raise ValueError(f'Status mismatch: {filename}')
    return list(sels)
def fetch_rows(cur):
    actual={}
    for name,(_,cols,_) in TABLES.items():
        cur.execute('SELECT '+','.join(cols)+' FROM '+name)
        actual[name]=[tuple(norm(c,v) for c,v in zip(cols,row)) for row in cur.fetchall()]
    return actual
def equal(a,b):
    return all(sorted(a[k],key=lambda r:r[0])==sorted(b[k],key=lambda r:r[0]) for k in TABLES)
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--data',type=Path,default=ROOT/'output'/'final_handover'); ap.add_argument('--offline',action='store_true'); args=ap.parse_args()
    here=Path(__file__).resolve().parent
    source=load_csv(args.data); summary=summarize(source)
    checked=verify_reference(source,MEMBER3/'SQL_Results')
    print('Approved handover validated. Four aggregate references agree:',', '.join(checked))
    if args.offline:
        print(json.dumps(summary,indent=2)); print('OFFLINE ONLY - live MySQL not tested'); return
    import mysql.connector
    password=getpass.getpass('Enter local MySQL root password (not displayed): ')
    conn=None
    try:
        conn=mysql.connector.connect(host='localhost',port=3306,user='root',password=password,autocommit=False,charset='utf8mb4')
        del password
        cur=conn.cursor()
        # Original Member 3 schema, no DROP or DELETE.
        for part in (MEMBER3/'SQL_Scripts'/'01_Database_Schema.sql').read_text(encoding='utf-8-sig').split(';'):
            if part.strip(): cur.execute(part)
        conn.commit()
        cur.execute('SELECT @@SESSION.sql_mode')
        mode=cur.fetchone()[0] or ''
        if 'STRICT_ALL_TABLES' not in mode.split(','):
            cur.execute('SET SESSION sql_mode=%s',(mode+',STRICT_ALL_TABLES' if mode else 'STRICT_ALL_TABLES',))
        actual=fetch_rows(cur)
        if any(actual.values()):
            if not equal(actual,source):
                raise ValueError('Existing database differs from approved handover. No records overwritten. Obtain approval before replacing the project database.')
            print('Existing database matches approved source. No insert necessary.')
        else:
            for name,(_,cols,_) in TABLES.items():
                query='INSERT INTO '+name+' ('+','.join(cols)+') VALUES ('+','.join(['%s']*len(cols))+')'
                cur.executemany(query,source[name])
                print(name+': '+str(len(source[name]))+' records loaded')
            actual=fetch_rows(cur)
            if not equal(actual,source): raise ValueError('Loaded rows differ from source; transaction rolled back.')
        cur.execute('SELECT COUNT(*) FROM Transactions t JOIN Accounts a USING(account_id)')
        if cur.fetchone()[0]!=1258: raise ValueError('Transaction/account relationship mismatch.')
        summary=summarize(actual)
        verify_reference(actual,MEMBER3/'SQL_Results')
        conn.commit()
        target=ROOT/'documentation'/'member5_mysql_validation.json'
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(json.dumps({'status':'PASS','database':DB,'row_comparison':'All four tables match approved CSV values (normalized types)','reference_checks':checked,**summary},indent=2)+'\n',encoding='utf-8')
        print(json.dumps(summary,indent=2)); print('MYSQL VALIDATION PASS - report:',target)
    except Exception as e:
        if conn is not None: conn.rollback()
        print('STOP:',e,file=sys.stderr); sys.exit(1)
    finally:
        if conn is not None: conn.close()
if __name__=='__main__': main()
