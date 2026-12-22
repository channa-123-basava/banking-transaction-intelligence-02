# Dashboard User & Workbook Guide

## 1. Interactive Streamlit Dashboard (`dashboard/app.py`)

### Five Interactive Sections
1. **Executive Overview:** Headline KPI metrics separating accepted (`1,258`) from inactive/blocked review (`227`) streams, distinct flagged transactions (`255`) vs rule hits (`286`), Daily & Monthly Trend charts, and an expandable cross-dataset validation check report.
2. **Transaction Analytics:** Interactive Payment Mode breakdown (`upi`, `imps`, `card`, `neft`, `atm` + failure counts), Top 10 Active Accounts, Branch-Wise Transaction Activity, and filtered CSV download.
3. **Suspicious Activity Monitoring:** Stacked Bar breakdown of all 7 detection rules (`R01`–`R07`) across streams, searchable & filterable **Transaction Investigation Table** (`1,485` rows across both streams with flag-only toggle), CSV export, and mandatory notice: *"Alert indicates investigation priority, NOT proof of fraud."*
4. **Risk Analysis:** Risk Category donut (`High Risk`: `19`, `Medium Risk`: `223`, `Low Risk`: `13`), Account Risk Scatter matrix (`76` distinct flagged accounts), and downloadable account escalation queue.
5. **Customer & Branch Analytics:** `320` clean customers by city/state, `418` accounts by type/status (explicitly noting preserved overdrafts), 12-branch KPI table, and expandable pipeline data-quality / quarantine logs (`3` quarantined transactions, `2` invalid accounts).

### Global Sidebar Filters
- **Transaction Date Range** (`2026-10-01` to `2026-12-20`)
- **Branch** (`12` standardized branches)
- **Payment Mode** (`UPI`, `IMPS`, `CARD`, `NEFT`, `ATM`)
- **Risk Category** (`High Risk`, `Medium Risk`, `Low Risk`, `Normal / Unflagged`)
- **Data Stream** (`FINAL_ACCEPTED`, `ETL_INACTIVE_BLOCKED_REVIEW`)
- **Actions:** `Reload Datasets from Disk` button + `Download Excel Dashboard (.xlsx)` button.

### Live Dashboard Screenshot

![Executive Overview Running Dashboard](screenshots/streamlit_executive_overview.png)

---

## 2. Automatic Excel Workbook (`dashboard/Banking_Transaction_Intelligence_Dashboard.xlsx`)

Generated automatically via [excel_generator.py](excel_generator.py) using `XlsxWriter`, containing **8 structured worksheets** with formatted KPI cards, native Excel charts, currency/integer formats, AutoFilters, and High/Medium/Low conditional color fills:

1. `Executive Dashboard` — KPI cards, monthly table, validation report, and Monthly Debit vs Credit column chart.
2. `Transaction Analysis` — Payment mode table + bar chart, Top 10 active accounts + bar chart, and 82-day trend table.
3. `Suspicious Activities` — `R01`–`R07` summary + stacked column chart + full `255`-row suspicious alert log.
4. `Risk Analysis` — Risk classification table + doughnut share chart + `76`-account escalation matrix with score data bars.
5. `Customer Analysis` — City distribution table + bar chart + complete `418`-row account directory.
6. `Branch Analysis` — `12`-branch metrics + managers + branch volume column chart.
7. `Data Quality` — End-to-end reconciliation, rejected master accounts, quarantined transactions, and loaded file inventory.
8. `Raw Data` — Frozen-header, AutoFiltered `1,485`-row full investigation table (`FINAL_ACCEPTED` + `ETL_INACTIVE_BLOCKED_REVIEW`).
