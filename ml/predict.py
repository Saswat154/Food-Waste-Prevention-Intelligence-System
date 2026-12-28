"""
Demand prediction module supporting both trained ML models and labelled baseline forecasts.
"""

from datetime import date, timedelta
from typing import Any, Dict, List
import pandas as pd
from ml.feature_engineering import _get_season


def predict_product_demand(
    product: Dict[str, Any],
    horizon_days: int = 7,
    trained_model: Any = None,
) -> List[Dict[str, Any]]:
    """
    Predict daily demand for a product over `horizon_days`.
    Uses the trained ML pipeline if available, otherwise falls back to a clearly labelled baseline.
    """
    today = date.today()
    base_sales = float(product.get("daily_sales", 0.0))
    category = str(product.get("category", "Other"))
    price = float(product.get("selling_price", 0.0))
    stock = float(product.get("quantity", 0.0))

    forecasts: List[Dict[str, Any]] = []
    prev_demand = base_sales

    for i in range(1, horizon_days + 1):
        f_date = today + timedelta(days=i)
        if trained_model is not None:
            row = pd.DataFrame(
                [
                    {
                        "category": category,
                        "selling_price": price,
                        "discount_pct": 0.0,
                        "day_of_week": f_date.weekday(),
                        "month": f_date.month,
                        "season": _get_season(f_date.month),
                        "previous_demand": prev_demand,
                        "stock_quantity": stock,
                    }
                ]
            )
            pred = max(0.0, float(trained_model.predict(row)[0]))
            model_label = "ML (GradientBoosting)"
        else:
            # Clearly labelled baseline: average daily sales with mild weekend uplift
            weekend_factor = 1.1 if f_date.weekday() in (4, 5, 6) else 0.95
            pred = round(max(0.0, base_sales * weekend_factor), 2)
            model_label = "Baseline (Historical Daily Avg)"

        prev_demand = pred
        forecasts.append(
            {
                "product_id": product.get("product_id"),
                "product_name": product.get("product_name"),
                "forecast_date": f_date.isoformat(),
                "predicted_demand": round(pred, 2),
                "model_used": model_label,
            }
        )

    return forecasts
