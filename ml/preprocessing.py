"""
Data preprocessing and missing-value handling for ML demand forecasting.
"""

import pandas as pd
import numpy as np


def preprocess_sales_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and sort sales data chronologically without data leakage."""
    if df.empty:
        return df

    data = df.copy()
    data["sale_date"] = pd.to_datetime(data["sale_date"], errors="coerce")
    data = data.dropna(subset=["sale_date"])
    data = data.sort_values("sale_date").reset_index(drop=True)

    numeric_cols = ["quantity_sold", "selling_price", "discount_pct", "stock_quantity"]
    for col in numeric_cols:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")
            data[col] = data[col].fillna(data[col].median() if data[col].notna().any() else 0.0)
        else:
            data[col] = 0.0

    if "category" in data.columns:
        data["category"] = data["category"].fillna("Other").astype(str)
    else:
        data["category"] = "Other"

    return data
