"""
Database operations for WasteWise AI.
Supports Supabase PostgreSQL when connected, and provides clean in-memory
demo data fallback when running without a live database.
"""

from datetime import date, timedelta
from typing import Any, Dict, List, Optional
import pandas as pd
from sqlalchemy import text
from database.connection import get_engine


def get_demo_inventory() -> List[Dict[str, Any]]:
    """Return realistic demo inventory records clearly marked for demo mode."""
    today = date.today()
    return [
        {
            "product_id": "WW-101",
            "product_name": "Organic Whole Milk (1L)",
            "category": "Dairy",
            "quantity": 120.0,
            "unit": "packets",
            "purchase_price": 2.10,
            "selling_price": 3.50,
            "purchase_date": (today - timedelta(days=5)).isoformat(),
            "expiry_date": (today + timedelta(days=2)).isoformat(),
            "daily_sales": 22.0,
            "supplier": "GreenValley Farms",
            "storage_type": "Refrigerated",
        },
        {
            "product_id": "WW-102",
            "product_name": "Artisan Sourdough Bread",
            "category": "Bakery",
            "quantity": 65.0,
            "unit": "loaves",
            "purchase_price": 1.80,
            "selling_price": 4.25,
            "purchase_date": (today - timedelta(days=2)).isoformat(),
            "expiry_date": (today + timedelta(days=1)).isoformat(),
            "daily_sales": 18.0,
            "supplier": "City Bakehouse",
            "storage_type": "Ambient",
        },
        {
            "product_id": "WW-103",
            "product_name": "Fresh Baby Spinach (250g)",
            "category": "Produce",
            "quantity": 95.0,
            "unit": "packs",
            "purchase_price": 1.40,
            "selling_price": 2.99,
            "purchase_date": (today - timedelta(days=4)).isoformat(),
            "expiry_date": (today + timedelta(days=3)).isoformat(),
            "daily_sales": 15.0,
            "supplier": "SunHarvest Co.",
            "storage_type": "Refrigerated",
        },
        {
            "product_id": "WW-104",
            "product_name": "Free-Range Chicken Breast",
            "category": "Meat & Poultry",
            "quantity": 45.0,
            "unit": "kg",
            "purchase_price": 6.50,
            "selling_price": 10.99,
            "purchase_date": (today - timedelta(days=3)).isoformat(),
            "expiry_date": (today + timedelta(days=2)).isoformat(),
            "daily_sales": 12.0,
            "supplier": "PurePasture Meats",
            "storage_type": "Refrigerated",
        },
        {
            "product_id": "WW-105",
            "product_name": "Greek Yogurt (500g)",
            "category": "Dairy",
            "quantity": 80.0,
            "unit": "tubs",
            "purchase_price": 2.00,
            "selling_price": 3.99,
            "purchase_date": (today - timedelta(days=6)).isoformat(),
            "expiry_date": (today + timedelta(days=7)).isoformat(),
            "daily_sales": 14.0,
            "supplier": "GreenValley Farms",
            "storage_type": "Refrigerated",
        },
        {
            "product_id": "WW-106",
            "product_name": "Hass Avocados",
            "category": "Produce",
            "quantity": 150.0,
            "unit": "pieces",
            "purchase_price": 0.85,
            "selling_price": 1.75,
            "purchase_date": (today - timedelta(days=4)).isoformat(),
            "expiry_date": (today + timedelta(days=4)).isoformat(),
            "daily_sales": 28.0,
            "supplier": "TropiFresh",
            "storage_type": "Ambient",
        },
        {
            "product_id": "WW-107",
            "product_name": "Atlantic Salmon Fillet",
            "category": "Seafood",
            "quantity": 30.0,
            "unit": "kg",
            "purchase_price": 11.00,
            "selling_price": 18.50,
            "purchase_date": (today - timedelta(days=1)).isoformat(),
            "expiry_date": (today + timedelta(days=1)).isoformat(),
            "daily_sales": 8.0,
            "supplier": "Nordic Catch",
            "storage_type": "Refrigerated",
        },
        {
            "product_id": "WW-108",
            "product_name": "Cold-Pressed Orange Juice",
            "category": "Beverages",
            "quantity": 110.0,
            "unit": "bottles",
            "purchase_price": 2.20,
            "selling_price": 4.50,
            "purchase_date": (today - timedelta(days=5)).isoformat(),
            "expiry_date": (today + timedelta(days=10)).isoformat(),
            "daily_sales": 16.0,
            "supplier": "CitrusDirect",
            "storage_type": "Refrigerated",
        },
    ]


def fetch_all_products() -> Optional[pd.DataFrame]:
    """Fetch all products from Supabase PostgreSQL. Returns None if DB not connected."""
    engine = get_engine()
    if engine is None:
        return None
    try:
        with engine.connect() as conn:
            df = pd.read_sql("SELECT * FROM products ORDER BY expiry_date ASC", conn)
        return df
    except Exception:
        return None


def upsert_product(record: Dict[str, Any]) -> bool:
    """Insert or update a product in Supabase PostgreSQL."""
    engine = get_engine()
    if engine is None:
        return False
    sql = text("""
        INSERT INTO products (
            product_id, product_name, category, quantity, unit,
            purchase_price, selling_price, purchase_date, expiry_date,
            daily_sales, supplier, storage_type, updated_at
        ) VALUES (
            :product_id, :product_name, :category, :quantity, :unit,
            :purchase_price, :selling_price, :purchase_date, :expiry_date,
            :daily_sales, :supplier, :storage_type, CURRENT_TIMESTAMP
        )
        ON CONFLICT (product_id) DO UPDATE SET
            product_name = EXCLUDED.product_name,
            category = EXCLUDED.category,
            quantity = EXCLUDED.quantity,
            unit = EXCLUDED.unit,
            purchase_price = EXCLUDED.purchase_price,
            selling_price = EXCLUDED.selling_price,
            purchase_date = EXCLUDED.purchase_date,
            expiry_date = EXCLUDED.expiry_date,
            daily_sales = EXCLUDED.daily_sales,
            supplier = EXCLUDED.supplier,
            storage_type = EXCLUDED.storage_type,
            updated_at = CURRENT_TIMESTAMP
    """)
    try:
        with engine.begin() as conn:
            conn.execute(sql, record)
        return True
    except Exception:
        return False


def delete_product_db(product_id: str) -> bool:
    """Delete a product from Supabase PostgreSQL."""
    engine = get_engine()
    if engine is None:
        return False
    try:
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM products WHERE product_id = :pid"), {"pid": product_id})
        return True
    except Exception:
        return False


def save_agent_log(run_id: str, agent_name: str, status: str, summary: str, tool_calls: str = "", execution_time_ms: int = 0) -> None:
    """Persist agent execution log to Supabase if connected."""
    engine = get_engine()
    if engine is None:
        return
    try:
        with engine.begin() as conn:
            conn.execute(
                text("""
                    INSERT INTO agent_execution_logs (run_id, agent_name, status, summary, tool_calls, execution_time_ms)
                    VALUES (:run_id, :agent_name, :status, :summary, :tool_calls, :execution_time_ms)
                """),
                {
                    "run_id": run_id,
                    "agent_name": agent_name,
                    "status": status,
                    "summary": summary,
                    "tool_calls": tool_calls,
                    "execution_time_ms": execution_time_ms,
                },
            )
    except Exception:
        pass
