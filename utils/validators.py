"""
Input validation and sanitization utilities for WasteWise AI.
"""

from datetime import date, datetime
from typing import Any, Dict, List, Tuple
import pandas as pd

REQUIRED_INVENTORY_COLUMNS = [
    "product_id",
    "product_name",
    "category",
    "quantity",
    "unit",
    "purchase_price",
    "selling_price",
    "purchase_date",
    "expiry_date",
    "daily_sales",
    "supplier",
    "storage_type",
]


def parse_date(value: Any) -> date:
    """Parse a date string or date/datetime object into a datetime.date."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d"):
            try:
                return datetime.strptime(value.strip(), fmt).date()
            except ValueError:
                continue
    raise ValueError(f"Invalid date format: {value}. Expected YYYY-MM-DD.")


def validate_product_record(record: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Validate a single product dictionary. Returns (is_valid, list_of_errors)."""
    errors: List[str] = []

    if not str(record.get("product_id", "")).strip():
        errors.append("Product ID is required.")
    if not str(record.get("product_name", "")).strip():
        errors.append("Product Name is required.")
    if not str(record.get("category", "")).strip():
        errors.append("Category is required.")

    for num_field in ("quantity", "purchase_price", "selling_price", "daily_sales"):
        try:
            val = float(record.get(num_field, 0))
            if val < 0:
                errors.append(f"{num_field} cannot be negative.")
        except (TypeError, ValueError):
            errors.append(f"{num_field} must be a valid number.")

    try:
        p_date = parse_date(record.get("purchase_date"))
        e_date = parse_date(record.get("expiry_date"))
        if e_date < p_date:
            errors.append("Expiry date cannot be earlier than purchase date.")
    except ValueError as exc:
        errors.append(str(exc))

    return len(errors) == 0, errors


def validate_inventory_csv(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """Validate an uploaded inventory DataFrame."""
    errors: List[str] = []
    df_cols = [c.strip().lower().replace(" ", "_") for c in df.columns]
    missing = [col for col in REQUIRED_INVENTORY_COLUMNS if col not in df_cols]
    if missing:
        errors.append(f"Missing required columns: {', '.join(missing)}")
    if df.empty:
        errors.append("Uploaded CSV is empty.")
    return len(errors) == 0, errors
