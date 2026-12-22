# Member 05 Individual Contribution Report

## 1. Member Overview

- **Member:** Member 5 — **Power BI Dashboard & End-to-End Integration**
- **Assigned Responsibility:** Building Power BI star-schema dimensions, fact marts, pre-aggregated analytical datasets, verified DAX KPI formulas, visual dashboard design guides, and the 9-stage orchestration runner (`demo/run_demo.py`).
- **Why This Component Is Needed:** Fraud analysts and banking leadership need interactive KPI cards, time trends, channel/branch comparisons, and a drill-down investigation queue backed directly by verified pipeline outputs rather than manual spreadsheets.

## 2. Summary of Deliverables Built

1. **Power BI Data Preparation Pipeline (`src/member_05_dashboard/dashboard_prep.py`):**
   - Joins master tables, accepted transactions, inactive/blocked review transactions, and risk detection results into `14` Power BI-ready CSV datasets in `dashboard/datasets/`.
   - Reconciles all `6` mandatory KPIs (`1,258` transactions, `INR 2,481,814.84` debit, `INR 884,042.03` credit, `108` failed, `255` suspicious, `6` high-risk accounts).
2. **Power BI Modeling & DAX Kit (`dashboard/`):**
   - Star-schema specification (`powerbi_data_model.md`), verified DAX script (`dax_measures.dax`), and page-by-page layout blueprint (`dashboard_layout_guide.md`).
   - Honestly documents that Power BI Desktop is not installed on the workstation; no `.pbix` file was fabricated.
3. **Unified System Demo (`demo/run_demo.py` & `demo/video_demonstration_script.md`):**
   - Connects Member 1 through Member 5 cleanly in one reproducible CLI command (`python demo/run_demo.py`).
