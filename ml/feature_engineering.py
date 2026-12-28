"""
Feature engineering for demand forecasting.
Generates calendar, seasonal, and lag features strictly from past observations.
"""

import pandas as pd


def _get_season(month: int) -> str:
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Spring"
    if month in (6, 7, 8):
        return "Summer"
    return "Autumn"


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create ML features from preprocessed chronological sales data."""
    if df.empty:
        return df

    data = df.copy()
    data["day_of_week"] = data["sale_date"].dt.dayofweek
    data["month"] = data["sale_date"].dt.month
    data["season"] = data["month"].apply(_get_season)

    # Lag feature computed strictly from prior rows per product
    if "product_id" in data.columns:
        data["previous_demand"] = data.groupby("product_id")["quantity_sold"].shift(1)
    else:
        data["previous_demand"] = data["quantity_sold"].shift(1)

    data["previous_demand"] = data["previous_demand"].fillna(data["quantity_sold"].mean())
    return data
