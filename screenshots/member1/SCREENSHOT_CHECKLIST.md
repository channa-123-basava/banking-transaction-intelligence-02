# Member 1 – Screenshot Evidence Checklist

**Target Folder:** `screenshots/member1/`
**Branch:** `day02/siddiq`

> **Policy Note:** IDE, CSV preview, and terminal screenshots must be captured manually by the author and are **never fabricated**. Previously captured screenshots (`S01`–`S10`) are preserved untouched inside `screenshots/member1/Member1_Evidence/`, and `S21_architecture_diagram.png` was rendered programmatically.

## Existing Preserved Evidence (`screenshots/member1/Member1_Evidence/`)
- `S01`–`S04`: Repository, workspace, branch verification (`day02/siddiq`), and folder structure setup
- `S05`–`S07b`: `inspect_master_data.py` inspection code and missing-input runtime execution
- `S08a`–`S10`: Automated `pytest` verification runs (`S10` shows `27 passed, 1 warning in 3.83s`)

## Manual Screenshots Required for Final Handover Validation (`S11`–`S20`) & Diagram (`S21`)

| ID | Screenshot Deliverable | Recommended Target Filename | What to Capture | Status |
|---|---|---|---|---|
| **S11** | Git commit history | `S11_git_commit_history.png` | Terminal running `git log --oneline -10` on `day02/siddiq` | **Manual Capture Needed** |
| **S12** | Final Git status | `S12_final_git_status.png` | Terminal running `git status --short --branch` showing `final_handover/`, `data/handover/`, `data/reports/actual/` | **Manual Capture Needed** |
| **S13** | Complete Member 1 source files | `S13_member1_source_files.png` | IDE explorer + editor showing `member1_master_data/` files | **Manual Capture Needed** |
| **S14** | Member 1 documentation folder | `S14_documentation_folder.png` | Explorer/IDE view of `documentation/member1/` including `member1_documentation.docx` & `.md` files | **Manual Capture Needed** |
| **S15** | Output manifest | `S15_output_manifest.png` | Rendered view of `documentation/member1/output_manifest.md` or `data/reports/actual/actual_handover_manifest.csv` | **Manual Capture Needed** |
| **S16** | Actual handover validation run | `S16_actual_handover_validation_execution.png` | Terminal showing Member 1 dry-run / validation execution on `data/handover/` (`320` customers, `418` accounts, `12` branches) | **Manual Capture Needed** |
| **S17** | Handover data preservation | `S17_data_handover_folder.png` | Explorer/terminal listing `data/handover/` and matching SHA-256 verification | **Manual Capture Needed** |
| **S18** | Preserved invalid accounts | `S18_invalid_accounts_handover.png` | Preview of `data/handover/invalid_accounts.csv` (`ACC00011`, `ACC00021`) and `actual_master_data_validation.csv` | **Manual Capture Needed** |
| **S19** | Actual quality & RI reports | `S19_actual_reports_preview.png` | Preview of `data/reports/actual/actual_data_quality_summary.csv` and `actual_referential_integrity.csv` | **Manual Capture Needed** |
| **S20** | Actual record reconciliation | `S20_actual_record_reconciliation.png` | Preview of `data/reports/actual/actual_record_reconciliation.csv` and final `pytest` (`27 passed`) | **Manual Capture Needed** |
| **S21** | Architecture diagram | `S21_architecture_diagram.png` | Programmatic Member 1 pipeline diagram (`matplotlib`, 300 DPI) | **Generated (`S21_architecture_diagram.png`)** |
