"""Dependency check, dataset validation, Excel generation, and Streamlit launcher."""

from __future__ import annotations

import argparse
from importlib import metadata
from pathlib import Path
import subprocess
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

REQUIRED_PACKAGES = ("pandas", "streamlit", "plotly", "XlsxWriter", "openpyxl")


def check_dependencies() -> list[str]:
    """Return list of missing required packages."""
    missing = []
    for pkg in REQUIRED_PACKAGES:
        try:
            metadata.version(pkg)
        except metadata.PackageNotFoundError:
            missing.append(pkg)
    return missing


def prepare_and_validate() -> int:
    """Validate inputs, print reconciliation checks, and refresh the Excel workbook."""
    missing = check_dependencies()
    if missing:
        print(f"ERROR: Missing required packages: {', '.join(missing)}")
        print("Install via: pip install -r requirements.txt")
        return 1

    from dashboard.excel_generator import DEFAULT_EXCEL_PATH, generate_excel_dashboard
    from dashboard.utils.data_loader import load_dashboard_data

    bundle = load_dashboard_data()
    print(f"Loaded datasets from: {bundle.datasets_dir} and {bundle.reports_dir}")
    if bundle.missing_files:
        print("WARNING - Missing expected dataset files (not fabricated):")
        for m in bundle.missing_files:
            print(f"  - {m}")
        if not bundle.is_core_ready:
            return 1

    print("\nValidation Checks:")
    for chk in bundle.validation_checks:
        status = "PASS" if chk.passed else "FAIL"
        print(f"  [{status}] {chk.check_name}: expected={chk.expected_value} | actual={chk.actual_value}")

    if not bundle.all_validations_passed:
        print("\nWARNING: One or more dataset consistency checks failed. Check outputs carefully.")

    from xlsxwriter.exceptions import FileCreateError

    try:
        excel_out = generate_excel_dashboard(DEFAULT_EXCEL_PATH, bundle=bundle)
        print(f"\nRefreshed Excel Dashboard: {excel_out} ({excel_out.stat().st_size:,} bytes)")
    except (PermissionError, FileCreateError) as exc:
        if DEFAULT_EXCEL_PATH.is_file():
            print(
                f"\nWARNING: Excel workbook is currently open/locked by another application ({exc}). "
                "Keeping existing workbook intact and continuing launch."
            )
        else:
            raise
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate data, refresh Excel dashboard, and launch Streamlit.")
    parser.add_argument("--validate-only", action="store_true", help="Check dependencies, validate datasets, and refresh Excel without launching Streamlit.")
    parser.add_argument("--port", type=int, default=8501, help="Port for local Streamlit server.")
    parser.add_argument("--headless", action="store_true", help="Launch Streamlit without auto-opening a browser window.")
    args = parser.parse_args()

    rc = prepare_and_validate()
    if rc != 0 or args.validate_only:
        return rc

    app_path = PROJECT_ROOT / "dashboard" / "app.py"
    cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(app_path),
        "--server.port",
        str(args.port),
        "--server.headless",
        "true" if args.headless else "false",
    ]
    print(f"\nLaunching Streamlit on http://localhost:{args.port} ...")
    return subprocess.call(cmd, cwd=str(PROJECT_ROOT))


if __name__ == "__main__":
    raise SystemExit(main())
