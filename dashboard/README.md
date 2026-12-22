# Banking Transaction Intelligence — Automated Analytics Dashboard

This module provides a **zero-manual-configuration, automated interactive web dashboard** (Python + Streamlit + Plotly + Pandas) paired with a **native 8-worksheet Excel workbook** (`XlsxWriter`), driven strictly by the repository's verified pipeline outputs under `dashboard/datasets/` and `reports/`.

## One-Command Execution (Windows)

```powershell
powershell -ExecutionPolicy Bypass -File dashboard/run_dashboard.ps1
```

This single command automatically:
1. Checks required Python dependencies (`pandas`, `streamlit`, `plotly`, `XlsxWriter`, `openpyxl`).
2. Loads actual datasets from `dashboard/datasets/` and `reports/`.
3. Validates accepted vs inactive/blocked stream separation (`1,258` vs `227`) and distinct suspicious transactions (`255`) vs individual rule hits (`286`).
4. Generates/refreshes `dashboard/Banking_Transaction_Intelligence_Dashboard.xlsx`.
5. Starts `dashboard/app.py` and opens `http://localhost:8501` in your local browser.

*(Optional verification without blocking on the web server: `powershell -ExecutionPolicy Bypass -File dashboard/run_dashboard.ps1 -ValidateOnly`)*

## Folder Architecture

- [app.py](app.py) — Streamlit main interactive dashboard (5 analytical sections + sidebar filters + CSV/Excel exports)
- [launch_dashboard.py](launch_dashboard.py) — Dependency check, dataset reconciliation verifier, Excel builder trigger, and Streamlit launcher
- [run_dashboard.ps1](run_dashboard.ps1) — Windows one-command PowerShell launcher
- [excel_generator.py](excel_generator.py) — Generates the 8-sheet workbook [Banking_Transaction_Intelligence_Dashboard.xlsx](Banking_Transaction_Intelligence_Dashboard.xlsx)
- `utils/` — [data_loader.py](utils/data_loader.py) (safe CSV reader, literal `Normal / Unflagged` preservation, reconciliation validator, dynamic filter & KPI engine)
- `components/` — [charts.py](components/charts.py) (Plotly charts) & [sections.py](components/sections.py) (5 page renderers)
- **Interactive Dashboard and Reporting Module:** Built cleanly atop pipeline data preparation outputs without manual chart configuration.
- `datasets/` — Existing `14` Power BI / dashboard CSV files (preserved untouched)
- `documentation/` & `powerbi/` — Existing Power BI DAX/star-schema guides (preserved untouched)
- Guides: [DASHBOARD_GUIDE.md](DASHBOARD_GUIDE.md), [DATA_SOURCE_MAPPING.md](DATA_SOURCE_MAPPING.md), and captured live screenshot [streamlit_executive_overview.png](screenshots/streamlit_executive_overview.png)

## Verified Headline Metrics Loaded from Actual CSVs

| Metric | Verified Baseline Value | Notes |
| :--- | ---: | :--- |
| Accepted Transactions (`FINAL_ACCEPTED`) | `1,258` | Core accepted ledger (`1,116` success, `108` failed, `34` pending) |
| Inactive / Blocked Held (`ETL_INACTIVE_BLOCKED_REVIEW`) | `227` | Preserved separately for Rule `R06`/`R03` review (`1,485` total evaluated) |
| Accepted Debit / Credit Volume | `INR 2,481,814.84` / `INR 884,042.03` | Reconciled directly from `fact_transactions.csv` |
| Distinct Suspicious Transactions | `255` | Zero double-counting across multi-rule transactions (`28` accepted + `227` review) |
| Individual Rule Alerts (`R01`–`R07`) | `286` | `33` accepted-stream rule triggers + `253` review-stream rule triggers |
| High-Risk Accounts / Flagged Unique Accounts | `6` / `76` | `6` High Risk, `63` Medium Risk, `7` Low Risk by account max risk tier |
| Clean Master Totals | `320` Customers / `418` Accounts / `12` Branches | Preserves `2` NULL contacts and `1` overdraft savings account (`ACC00016`) |
