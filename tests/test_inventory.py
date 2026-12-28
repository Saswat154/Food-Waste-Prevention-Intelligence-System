from datetime import date, timedelta
import pandas as pd
from utils.validators import validate_inventory_csv, validate_product_record


def test_validate_product_record_valid():
    today = date.today()
    rec = {
        "product_id": "WW-201",
        "product_name": "Fresh Milk",
        "category": "Dairy",
        "quantity": 50,
        "unit": "liters",
        "purchase_price": 2.0,
        "selling_price": 3.5,
        "purchase_date": today.isoformat(),
        "expiry_date": (today + timedelta(days=4)).isoformat(),
        "daily_sales": 10,
        "supplier": "FarmCo",
        "storage_type": "Refrigerated",
    }
    ok, errs = validate_product_record(rec)
    assert ok is True
    assert errs == []


def test_validate_product_record_invalid_expiry():
    today = date.today()
    rec = {
        "product_id": "WW-202",
        "product_name": "Bread",
        "category": "Bakery",
        "quantity": 10,
        "unit": "loaves",
        "purchase_price": 1.5,
        "selling_price": 3.0,
        "purchase_date": today.isoformat(),
        "expiry_date": (today - timedelta(days=1)).isoformat(),
        "daily_sales": 5,
    }
    ok, errs = validate_product_record(rec)
    assert ok is False
    assert any("Expiry date" in e for e in errs)


def test_validate_inventory_csv_missing_cols():
    df = pd.DataFrame([{"product_id": "1", "product_name": "Milk"}])
    ok, errs = validate_inventory_csv(df)
    assert ok is False
    assert len(errs) > 0
