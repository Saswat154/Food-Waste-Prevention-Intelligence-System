"""
Forecasting service that generates synthetic-free or demo historical sales
for model training and runs product demand predictions.
"""

from datetime import date, timedelta
from typing import Any, Dict, List
import numpy as np
import pandas as pd
from ml.predict import predict_product_demand
from ml.train import train_demand_model


def build_demo_sales_history(inventory_df: pd.DataFrame, days: int = 30) -> pd.DataFrame:
    """
    Generate a 30-day historical sales series from current inventory daily_sales
    for demo/training purposes when no external sales table is populated.
    """
    if inventory_df.empty:
        return pd.DataFrame()

    rng = np.random.default_rng(42)
    today = date.today()
    rows: List[Dict[str, Any]] = []

    for _, prod in inventory_df.iterrows():
        base = float(prod.get("daily_sales", 5.0))
        for d in range(days, 0, -1):
            s_date = today - timedelta(days=d)
            weekend_boost = 1.15 if s_date.weekday() in (4, 5, 6) else 0.95
            noise = rng.normal(1.0, 0.12)
            qty = max(0.0, round(base * weekend_boost * noise, 2))
            rows.append(
                {
                    "product_id": prod["product_id"],
                    "category": prod["category"],
                    "sale_date": s_date.isoformat(),
                    "quantity_sold": qty,
                    "selling_price": float(prod["selling_price"]),
                    "discount_pct": 0.0,
                    "stock_quantity": float(prod["quantity"]),
                }
            )
    return pd.DataFrame(rows)


def run_forecasting_pipeline(inventory_df: pd.DataFrame, horizon_days: int = 7) -> Dict[str, Any]:
    """Train ML model on available sales history and predict demand for all products."""
    sales_df = build_demo_sales_history(inventory_df, days=30)
    train_result = train_demand_model(sales_df)
    model = train_result.get("model")

    all_forecasts: List[Dict[str, Any]] = []
    for _, prod in inventory_df.iterrows():
        preds = predict_product_demand(prod.to_dict(), horizon_days=horizon_days, trained_model=model)
        all_forecasts.extend(preds)

    return {
        "train_status": train_result["status"],
        "metrics": train_result["metrics"],
        "message": train_result["message"],
        "forecasts_df": pd.DataFrame(all_forecasts),
    }
