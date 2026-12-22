"""Reusable field standardization and validation rules for Member 1 master data."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
import re
import sys
from typing import Any, Mapping, Optional

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from member1_master_data.config import (
    CURRENCY_SYMBOL_RE,
    DATE_FORMATS,
    EMAIL_RE,
    FLOAT_RE,
    INTEGER_RE,
    MIN_VALID_DATE,
    MISSING_TOKENS,
    PHONE_ALLOWED_CHARS_RE,
    STATE_ALIAS_MAP,
    VALID_ACCOUNT_STATUS_MAP,
    VALID_ACCOUNT_TYPE_MAP,
)


def is_missing_value(value: Any) -> bool:
    """Return True when a value is None, NaN, empty, or a standard null token."""
    if value is None:
        return True
    if isinstance(value, float) and value != value:  # NaN check without numpy dependency
        return True
    return str(value).strip().lower() in MISSING_TOKENS


def standardize_whitespace(value: Any) -> str:
    """Trim outer whitespace and collapse internal runs to a single space."""
    if is_missing_value(value):
        return ""
    return re.sub(r"\s+", " ", str(value).strip())


def standardize_identifier(value: Any) -> str:
    """Normalize an ID value by trimming whitespace without altering characters."""
    return standardize_whitespace(value)


def standardize_person_name(value: Any) -> str:
    """Standardize a person's name with normalized whitespace and Title Case."""
    cleaned = standardize_whitespace(value)
    return cleaned.title() if cleaned else ""


def standardize_city(value: Any) -> str:
    """Standardize city names via whitespace collapse and Title Case."""
    cleaned = standardize_whitespace(value)
    return cleaned.title() if cleaned else ""


def standardize_state(value: Any) -> str:
    """Standardize state names using known abbreviations and Title Case."""
    cleaned = standardize_whitespace(value)
    if not cleaned:
        return ""
    alias = STATE_ALIAS_MAP.get(cleaned.lower())
    if alias is not None:
        return alias
    return cleaned.title()


def standardize_branch_name(value: Any) -> str:
    """Standardize branch names consistently across Account and Branch masters."""
    cleaned = standardize_whitespace(value)
    return cleaned.title() if cleaned else ""


def validate_email(value: Any) -> tuple[bool, str, str]:
    """Validate and normalize an email address to lowercase."""
    cleaned = standardize_whitespace(value)
    if not cleaned:
        return False, "", "MISSING_REQUIRED_FIELD:email"

    normalized = cleaned.lower()
    if " " in normalized or ".." in normalized or not EMAIL_RE.match(normalized):
        return False, normalized, "INVALID_EMAIL_FORMAT"

    local_part, domain = normalized.split("@", 1)
    if local_part.startswith(".") or local_part.endswith("."):
        return False, normalized, "INVALID_EMAIL_FORMAT"
    if domain.startswith(".") or domain.endswith(".") or domain.startswith("-") or domain.endswith("-"):
        return False, normalized, "INVALID_EMAIL_FORMAT"

    return True, normalized, ""


def validate_phone_number(value: Any) -> tuple[bool, str, str]:
    """Validate and standardize a phone number without inventing missing digits."""
    cleaned = standardize_whitespace(value)
    if not cleaned:
        return False, "", "MISSING_REQUIRED_FIELD:phone_number"

    if not PHONE_ALLOWED_CHARS_RE.match(cleaned):
        return False, cleaned, "INVALID_PHONE_NUMBER"

    # Reject misplaced '+' signs inside the string (only optional leading '+' is valid).
    if "+" in cleaned[1:]:
        return False, cleaned, "INVALID_PHONE_NUMBER"

    has_leading_plus = cleaned.startswith("+")
    digits = re.sub(r"\D", "", cleaned)

    if len(digits) < 10 or len(digits) > 15:
        return False, cleaned, "INVALID_PHONE_NUMBER"

    if set(digits) == {"0"}:
        return False, cleaned, "INVALID_PHONE_NUMBER"

    # Standardize domestic 10-digit numbers or explicit +country-code numbers cleanly.
    if has_leading_plus:
        normalized = f"+{digits}"
    elif len(digits) == 11 and digits.startswith("0"):
        normalized = digits[1:]
    else:
        normalized = digits

    return True, normalized, ""


def validate_date(
    value: Any,
    field_name: str,
    max_date: Optional[date] = None,
) -> tuple[bool, str, str]:
    """Parse and validate a date string, returning ISO YYYY-MM-DD when valid."""
    cleaned = standardize_whitespace(value)
    if not cleaned:
        return False, "", f"MISSING_REQUIRED_FIELD:{field_name}"

    upper_bound = max_date or date.today()
    parsed_dt: Optional[datetime] = None
    for fmt in DATE_FORMATS:
        try:
            parsed_dt = datetime.strptime(cleaned, fmt)
            break
        except ValueError:
            continue

    if parsed_dt is None:
        return False, cleaned, f"INVALID_DATE:{field_name}"

    parsed_date = parsed_dt.date()
    if parsed_date < MIN_VALID_DATE or parsed_date > upper_bound:
        return False, cleaned, f"OUT_OF_RANGE_DATE:{field_name}"

    return True, parsed_date.isoformat(), ""


def validate_account_type(value: Any) -> tuple[bool, str, str]:
    """Validate and standardize account_type to 'Savings' or 'Current'."""
    cleaned = standardize_whitespace(value)
    if not cleaned:
        return False, "", "MISSING_REQUIRED_FIELD:account_type"

    canonical = VALID_ACCOUNT_TYPE_MAP.get(cleaned.lower())
    if canonical is None:
        return False, cleaned, "INVALID_ACCOUNT_TYPE"

    return True, canonical, ""


def validate_account_status(value: Any) -> tuple[bool, str, str]:
    """Validate and standardize account_status to Active, Inactive, or Blocked."""
    cleaned = standardize_whitespace(value)
    if not cleaned:
        return False, "", "MISSING_REQUIRED_FIELD:account_status"

    canonical = VALID_ACCOUNT_STATUS_MAP.get(cleaned.lower())
    if canonical is None:
        return False, cleaned, "INVALID_ACCOUNT_STATUS"

    return True, canonical, ""


def validate_balance(
    value: Any,
    account_type: str = "",
) -> tuple[bool, Optional[float], str, str]:
    """Validate numeric available_balance and flag negative balances for review.

    Negative balances are NOT rejected outright because Current overdrafts and
    fee-adjusted Savings accounts can legitimately carry negative balances that
    require domain review rather than automatic deletion.
    """
    cleaned = standardize_whitespace(value)
    if not cleaned:
        return False, None, "", "MISSING_REQUIRED_FIELD:available_balance"

    # Allow clean thousand separators and leading currency prefixes before or after sign.
    sign = ""
    candidate = cleaned
    if candidate[0] in {"+", "-"}:
        sign = candidate[0]
        candidate = candidate[1:].strip()
    candidate = CURRENCY_SYMBOL_RE.sub("", candidate).replace(",", "").strip()
    if candidate and candidate[0] in {"+", "-"} and not sign:
        sign = candidate[0]
        candidate = candidate[1:].strip()
    candidate = f"{sign}{candidate}"
    if not (INTEGER_RE.match(candidate) or FLOAT_RE.match(candidate)):
        return False, None, "", "INVALID_NUMERIC_BALANCE"

    try:
        numeric_value = round(float(candidate), 2)
    except ValueError:
        return False, None, "", "INVALID_NUMERIC_BALANCE"

    review_flag = ""
    if numeric_value < 0:
        if account_type == "Current":
            review_flag = "NEGATIVE_BALANCE_OVERDRAFT_REVIEW"
        else:
            review_flag = "NEGATIVE_BALANCE_REVIEW"

    return True, numeric_value, review_flag, ""


def validate_customer_record(
    raw_row: Mapping[str, Any],
    max_date: Optional[date] = None,
) -> tuple[dict[str, Any], list[str]]:
    """Standardize and validate one Customer Master record."""
    reasons: list[str] = []

    customer_id = standardize_identifier(raw_row.get("customer_id", ""))
    if not customer_id:
        reasons.append("MISSING_REQUIRED_FIELD:customer_id")

    customer_name = standardize_person_name(raw_row.get("customer_name", ""))
    if not customer_name:
        reasons.append("MISSING_REQUIRED_FIELD:customer_name")

    email_ok, email_val, email_reason = validate_email(raw_row.get("email", ""))
    if not email_ok:
        reasons.append(email_reason)

    phone_ok, phone_val, phone_reason = validate_phone_number(raw_row.get("phone_number", ""))
    if not phone_ok:
        reasons.append(phone_reason)

    city = standardize_city(raw_row.get("city", ""))
    if not city:
        reasons.append("MISSING_REQUIRED_FIELD:city")

    state = standardize_state(raw_row.get("state", ""))
    if not state:
        reasons.append("MISSING_REQUIRED_FIELD:state")

    date_ok, reg_date, date_reason = validate_date(
        raw_row.get("registration_date", ""),
        "registration_date",
        max_date=max_date,
    )
    if not date_ok:
        reasons.append(date_reason)

    cleaned = {
        "customer_id": customer_id,
        "customer_name": customer_name,
        "email": email_val,
        "phone_number": phone_val,
        "city": city,
        "state": state,
        "registration_date": reg_date,
    }
    return cleaned, reasons


def validate_account_record(
    raw_row: Mapping[str, Any],
    max_date: Optional[date] = None,
) -> tuple[dict[str, Any], list[str], str]:
    """Standardize and validate one Account Master record (excluding FK checks)."""
    reasons: list[str] = []

    account_id = standardize_identifier(raw_row.get("account_id", ""))
    if not account_id:
        reasons.append("MISSING_REQUIRED_FIELD:account_id")

    customer_id = standardize_identifier(raw_row.get("customer_id", ""))
    if not customer_id:
        reasons.append("MISSING_CUSTOMER_ID")

    type_ok, account_type, type_reason = validate_account_type(raw_row.get("account_type", ""))
    if not type_ok:
        reasons.append(type_reason)

    branch_name = standardize_branch_name(raw_row.get("branch_name", ""))
    if not branch_name:
        reasons.append("MISSING_REQUIRED_FIELD:branch_name")

    date_ok, open_date, date_reason = validate_date(
        raw_row.get("account_open_date", ""),
        "account_open_date",
        max_date=max_date,
    )
    if not date_ok:
        reasons.append(date_reason)

    status_ok, account_status, status_reason = validate_account_status(
        raw_row.get("account_status", "")
    )
    if not status_ok:
        reasons.append(status_reason)

    bal_ok, balance_val, review_flag, bal_reason = validate_balance(
        raw_row.get("available_balance", ""),
        account_type=account_type if type_ok else "",
    )
    if not bal_ok:
        reasons.append(bal_reason)

    cleaned = {
        "account_id": account_id,
        "customer_id": customer_id,
        "account_type": account_type,
        "branch_name": branch_name,
        "account_open_date": open_date,
        "account_status": account_status,
        "available_balance": f"{balance_val:.2f}" if balance_val is not None else "",
    }
    return cleaned, reasons, review_flag


def validate_branch_record(raw_row: Mapping[str, Any]) -> tuple[dict[str, Any], list[str]]:
    """Standardize and validate one Branch Master record."""
    reasons: list[str] = []

    branch_id = standardize_identifier(raw_row.get("branch_id", ""))
    if not branch_id:
        reasons.append("MISSING_REQUIRED_FIELD:branch_id")

    branch_name = standardize_branch_name(raw_row.get("branch_name", ""))
    if not branch_name:
        reasons.append("MISSING_REQUIRED_FIELD:branch_name")

    city = standardize_city(raw_row.get("city", ""))
    if not city:
        reasons.append("MISSING_REQUIRED_FIELD:city")

    state = standardize_state(raw_row.get("state", ""))
    if not state:
        reasons.append("MISSING_REQUIRED_FIELD:state")

    branch_manager = standardize_person_name(raw_row.get("branch_manager", ""))
    if not branch_manager:
        reasons.append("MISSING_REQUIRED_FIELD:branch_manager")

    cleaned = {
        "branch_id": branch_id,
        "branch_name": branch_name,
        "city": city,
        "state": state,
        "branch_manager": branch_manager,
    }
    return cleaned, reasons
