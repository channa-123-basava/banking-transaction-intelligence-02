"""Shared configuration, schemas, paths, and domain rules for Member 1."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
import re


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DEFAULT_CLEANED_DIR = PROJECT_ROOT / "data" / "cleaned"
DEFAULT_INVALID_DIR = PROJECT_ROOT / "data" / "invalid"
DEFAULT_REPORTS_DIR = PROJECT_ROOT / "data" / "reports"

# Common missing-value markers encountered in raw CSV exports.
MISSING_TOKENS = frozenset({"", "null", "none", "nan", "na", "n/a", "#n/a", "nil"})

# Candidate encodings ordered from strict UTF-8 (with optional BOM) to Windows fallback.
ENCODINGS_TO_TRY: tuple[str, ...] = ("utf-8-sig", "utf-8", "cp1252")

INTEGER_RE = re.compile(r"^[+-]?\d+$")
FLOAT_RE = re.compile(r"^[+-]?(?:\d+\.\d*|\.\d+)$")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_ALLOWED_CHARS_RE = re.compile(r"^[+\d\s().-]+$")
CURRENCY_SYMBOL_RE = re.compile(r"^(?:INR|USD|EUR|GBP|RS\.?|\$|₹|€|£)\s*", re.IGNORECASE)

MIN_VALID_DATE = date(1900, 1, 1)

DATE_FORMATS: tuple[str, ...] = (
    "%Y-%m-%d",
    "%d-%m-%Y",
    "%d/%m/%Y",
    "%Y/%m/%d",
    "%m/%d/%Y",
    "%d-%b-%Y",
    "%d-%B-%Y",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%d %H:%M:%S.%f",
    "%Y-%m-%dT%H:%M:%S.%f",
)

VALID_ACCOUNT_TYPE_MAP: dict[str, str] = {
    "savings": "Savings",
    "current": "Current",
}

VALID_ACCOUNT_STATUS_MAP: dict[str, str] = {
    "active": "Active",
    "inactive": "Inactive",
    "blocked": "Blocked",
}

# Unambiguous state abbreviations / variants standardized to canonical full names.
STATE_ALIAS_MAP: dict[str, str] = {
    "ap": "Andhra Pradesh",
    "ar": "Arunachal Pradesh",
    "as": "Assam",
    "br": "Bihar",
    "cg": "Chhattisgarh",
    "ct": "Chhattisgarh",
    "dl": "Delhi",
    "nct of delhi": "Delhi",
    "new delhi": "Delhi",
    "ga": "Goa",
    "gj": "Gujarat",
    "hr": "Haryana",
    "hp": "Himachal Pradesh",
    "jh": "Jharkhand",
    "jk": "Jammu And Kashmir",
    "ka": "Karnataka",
    "kl": "Kerala",
    "mh": "Maharashtra",
    "mn": "Manipur",
    "ml": "Meghalaya",
    "mz": "Mizoram",
    "mp": "Madhya Pradesh",
    "nl": "Nagaland",
    "od": "Odisha",
    "or": "Odisha",
    "orissa": "Odisha",
    "pb": "Punjab",
    "py": "Puducherry",
    "rj": "Rajasthan",
    "sk": "Sikkim",
    "tn": "Tamil Nadu",
    "tg": "Telangana",
    "ts": "Telangana",
    "tr": "Tripura",
    "uk": "Uttarakhand",
    "ut": "Uttarakhand",
    "up": "Uttar Pradesh",
    "wb": "West Bengal",
    "ch": "Chandigarh",
}


@dataclass(frozen=True)
class DatasetSpec:
    """Expected file locations, schema columns, and key metadata for a master dataset."""

    dataset_key: str
    display_name: str
    primary_filename: str
    alternate_filenames: tuple[str, ...]
    expected_columns: tuple[str, ...]
    required_columns: tuple[str, ...]
    primary_key: str
    id_columns: tuple[str, ...]
    clean_filename: str
    invalid_filename: str


DATASET_SPECS: tuple[DatasetSpec, ...] = (
    DatasetSpec(
        dataset_key="customer_master",
        display_name="Customer Master",
        primary_filename="customer_master.csv",
        alternate_filenames=("customers_master.csv", "customers.csv", "customer.csv"),
        expected_columns=(
            "customer_id",
            "customer_name",
            "email",
            "phone_number",
            "city",
            "state",
            "registration_date",
        ),
        required_columns=(
            "customer_id",
            "customer_name",
            "email",
            "phone_number",
            "city",
            "state",
            "registration_date",
        ),
        primary_key="customer_id",
        id_columns=("customer_id",),
        clean_filename="clean_customers.csv",
        invalid_filename="invalid_customers.csv",
    ),
    DatasetSpec(
        dataset_key="account_master",
        display_name="Account Master",
        primary_filename="account_master.csv",
        alternate_filenames=("accounts_master.csv", "accounts.csv", "account.csv"),
        expected_columns=(
            "account_id",
            "customer_id",
            "account_type",
            "branch_name",
            "account_open_date",
            "account_status",
            "available_balance",
        ),
        required_columns=(
            "account_id",
            "customer_id",
            "account_type",
            "branch_name",
            "account_open_date",
            "account_status",
            "available_balance",
        ),
        primary_key="account_id",
        id_columns=("account_id", "customer_id"),
        clean_filename="clean_accounts.csv",
        invalid_filename="invalid_accounts.csv",
    ),
    DatasetSpec(
        dataset_key="branch_master",
        display_name="Branch Master",
        primary_filename="branch_master.csv",
        alternate_filenames=("branches_master.csv", "branches.csv", "branch.csv"),
        expected_columns=(
            "branch_id",
            "branch_name",
            "city",
            "state",
            "branch_manager",
        ),
        required_columns=(
            "branch_id",
            "branch_name",
            "city",
            "state",
            "branch_manager",
        ),
        primary_key="branch_id",
        id_columns=("branch_id",),
        clean_filename="clean_branches.csv",
        invalid_filename="invalid_branches.csv",
    ),
)

DATASET_SPEC_MAP: dict[str, DatasetSpec] = {
    spec.dataset_key: spec for spec in DATASET_SPECS
}
