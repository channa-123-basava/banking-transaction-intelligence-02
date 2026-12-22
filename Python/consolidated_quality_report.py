
from pathlib import Path
import pandas as pd

# Project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Report folder
REPORT_DIR = BASE_DIR / "reports"

# Existing reports
transaction_report = REPORT_DIR / "cleaning_summary.csv"
master_report = REPORT_DIR / "advanced_cleaning_summary.csv"

# Check whether both reports exist
if not transaction_report.exists():
    raise FileNotFoundError(f"Missing file: {transaction_report}")

if not master_report.exists():
    raise FileNotFoundError(f"Missing file: {master_report}")

# Read both reports
transaction_df = pd.read_csv(transaction_report)
master_df = pd.read_csv(master_report)

# Identify the source of each report
transaction_df.insert(0, "Report_Source", "Transaction Cleaning")
master_df.insert(0, "Report_Source", "Master Data Cleaning")

# Combine both reports
consolidated_df = pd.concat(
    [transaction_df, master_df],
    ignore_index=True,
    sort=False
)

# Save consolidated report
output_file = REPORT_DIR / "consolidated_quality_report.csv"

consolidated_df.to_csv(output_file, index=False)

# Display results
print("=" * 60)
print("CONSOLIDATED DATA QUALITY REPORT")
print("=" * 60)

print("\nTransaction cleaning report:")
print(transaction_df.to_string(index=False))

print("\nMaster data cleaning report:")
print(master_df.to_string(index=False))

print("\nConsolidated report saved successfully!")
print(f"Location: {output_file}")
print(f"Total report rows: {len(consolidated_df)}")
