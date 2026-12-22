"""Install Member 4's five MySQL views and verify Python/SQL risk results.
Uses local approved CSVs; never exports individual-level records.
"""
import sys, getpass, json, re, argparse
from pathlib import Path
from collections import Counter
from setup_mysql import ROOT, DB, TABLES, load_csv, fetch_rows, equal, summarize
HERE=ROOT
sys.path.insert(0,str(HERE/'risk_analytics'))
import data_loader
from suspicious_activity import detect_suspicious_activity
from risk_scoring import calculate_risk_score
from risk_classification import apply_risk_classification
RULES=[f'R{i:02}' for i in range(1,9)]
FIELDS=RULES+['rules_triggered','suspicious_flag','risk_score','risk_level']
EXPECTED_RULES=dict(zip(RULES,[5,8,2,275,1,9,4,0]))
EXPECTED_LEVELS={'Low':1240,'Medium':13,'High':4,'Critical':1}
def calculate(data):
    data_loader.DATA_DIR=data
    t,*_=data_loader.load_data()
    r=apply_risk_classification(calculate_risk_score(detect_suspicious_activity(t)))
    if len(r)!=1258 or r.transaction_id.nunique()!=1258: raise ValueError('Unexpected risk record count')
    rules={k:int(r[k].sum()) for k in RULES}
    levels={str(k):int(v) for k,v in r.risk_level.value_counts().items()}
    suspicious=int(r.suspicious_flag.sum())
    if rules!=EXPECTED_RULES or levels!=EXPECTED_LEVELS or suspicious!=296: raise ValueError('Risk results do not match Member 4 published aggregates')
    return r,{'total_transactions':len(r),'suspicious_transactions':suspicious,'unflagged_transactions':len(r)-suspicious,'flagged_percentage':round(suspicious/len(r)*100,2),'risk_counts':levels,'high_priority':levels['High']+levels['Critical'],'max_score':int(r.risk_score.max()),'average_score':round(float(r.risk_score.mean()),2),'rule_counts':rules}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--data',type=Path,default=ROOT/'output'/'final_handover'); ap.add_argument('--offline',action='store_true'); args=ap.parse_args()
    approved=load_csv(args.data); summarize(approved)
    r,summary=calculate(args.data)
    print('Python risk outputs match Member 4 reference reports.')
    print(json.dumps(summary,indent=2))
    if args.offline: print('OFFLINE PASS - live MySQL not tested'); return
    import mysql.connector
    conn=None
    try:
        conn=mysql.connector.connect(host='localhost',port=3306,user='root',password=getpass.getpass('Enter local MySQL root password (not displayed): '),database=DB)
        cur=conn.cursor()
        if not equal(fetch_rows(cur),approved): raise ValueError('MySQL tables differ from approved handover; risk views not installed.')
        views=0
        for name in ['01_suspicious_activity.sql','02_risk_scoring.sql','03_risk_classification.sql']:
            sql=(HERE/'risk_analytics'/'sql'/name).read_text(encoding='utf-8-sig')
            sql=re.sub(r'(?m)^\s*--[^\n]*','',sql)
            for stmt in sql.split(';'):
                stmt=stmt.strip()
                if stmt.upper().startswith('CREATE OR REPLACE VIEW '):
                    cur.execute(stmt); views+=1
        if views!=5: raise ValueError(f'Expected five views, installed {views}')
        cur.execute('SELECT transaction_id, '+', '.join(FIELDS)+' FROM m4_risk_classification')
        actual={str(row[0]):tuple(int(x) if i<11 else str(x) for i,x in enumerate(row[1:])) for row in cur.fetchall()}
        expected={str(row[0]):tuple(int(x) if i<11 else str(x) for i,x in enumerate(row[1:])) for row in r[['transaction_id']+FIELDS].itertuples(index=False,name=None)}
        if len(actual)!=1258 or actual.keys()!=expected.keys():raise ValueError('Transaction IDs do not match')
        mismatches={k:sum(actual[id][i]!=expected[id][i] for id in expected) for i,k in enumerate(FIELDS)}
        if any(mismatches.values()):raise ValueError('Python/MySQL mismatch: '+str(mismatches))
        conn.commit()
        summary.update({'status':'PASS','views_installed':views,'compared_transactions':len(expected),'compared_columns':len(FIELDS),'compared_values':len(expected)*len(FIELDS),'unmatched_ids':0,'mismatches':mismatches})
        out=ROOT/'documentation'/'member5_risk_validation.json';out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
        print('MYSQL RISK VALIDATION PASS:', len(expected)*len(FIELDS), 'values compared; zero mismatches.')
        print('Report:',out)
    except Exception as e:
        print('STOP:',e,file=sys.stderr);sys.exit(1)
    finally:
        if conn is not None:conn.close()
if __name__=='__main__':main()
